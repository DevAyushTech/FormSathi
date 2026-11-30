import asyncio

import httpx
import pymupdf
import pytest

from app.services import scheme_retrieval as retrieval


@pytest.fixture(autouse=True)
def clean_cache(monkeypatch):
    retrieval.clear_cache()
    monkeypatch.setattr(retrieval, "_public_host", lambda url: True)
    yield
    retrieval.clear_cache()


def result_html(url="https://scholarship.gov.in/schemes/example"):
    return f"""
    <div class="result">
      <a class="result__a" href="{url}">Official Scholarship Scheme</a>
      <a class="result__snippet">Government notice explains eligibility and application rules.</a>
    </div>
    """


def test_retrieve_fetches_official_page_and_returns_citation_metadata():
    calls = []

    def handler(request):
        calls.append(str(request.url))
        if request.url.host == "html.duckduckgo.com":
            return httpx.Response(200, text=result_html(), headers={"content-type": "text/html"})
        return httpx.Response(
            200,
            text="<html><script>ignore this</script><h1>Scholarship notice</h1><p>Students must apply before 30 June.</p></html>",
            headers={"content-type": "text/html"},
        )

    found = asyncio.run(retrieval.retrieve(
        "SVMCM scholarship eligibility deadline", transport=httpx.MockTransport(handler)
    ))

    assert len(found) == 1
    assert found[0]["is_official"] is True
    assert found[0]["source_type"] == "official_government_page"
    assert found[0]["official_url"] == "https://scholarship.gov.in/schemes/example"
    assert "Students must apply before 30 June" in found[0]["excerpt"]
    assert "retrieved_at" in found[0]
    assert len(calls) == 2


def test_retrieval_cache_prevents_duplicate_network_calls():
    calls = 0

    def handler(request):
        nonlocal calls
        calls += 1
        if request.url.host == "html.duckduckgo.com":
            return httpx.Response(200, text=result_html(), headers={"content-type": "text/html"})
        return httpx.Response(200, text="<p>Official information.</p>", headers={"content-type": "text/html"})

    transport = httpx.MockTransport(handler)
    first = asyncio.run(retrieval.retrieve("Kanyashree scheme", transport=transport))
    second = asyncio.run(retrieval.retrieve("Kanyashree scheme", transport=transport))

    assert first == second
    assert calls == 2


def test_non_scheme_chat_does_not_trigger_search():
    found = asyncio.run(retrieval.retrieve("Hello, how are you?"))
    assert found == []


def test_rejects_commercial_results_and_uses_institutional_fallback():
    searches = []

    def handler(request):
        if request.url.host == "html.duckduckgo.com":
            searches.append(request.url.params.get("q", ""))
            if len(searches) == 1:
                return httpx.Response(
                    200,
                    text=result_html("https://random-blog.example/scholarship"),
                    headers={"content-type": "text/html"},
                )
            return httpx.Response(
                200,
                text=result_html("https://university.ac.in/scholarships"),
                headers={"content-type": "text/html"},
            )
        if request.url.host == "www.google.com":
            return httpx.Response(200, text="<html>No official result</html>",
                                  headers={"content-type": "text/html"})
        return httpx.Response(200, text="<p>Institutional scholarship information.</p>", headers={"content-type": "text/html"})

    found = asyncio.run(retrieval.retrieve(
        "engineering scholarship eligibility", transport=httpx.MockTransport(handler)
    ))

    assert len(searches) == 2
    assert len(found) == 1
    assert found[0]["is_official"] is False
    assert found[0]["source_type"] == "institutional_page"
    assert found[0]["official_url"] == "https://university.ac.in/scholarships"


def test_url_allowlist_blocks_http_private_and_non_government_domains():
    assert retrieval._normalise_url("http://example.gov.in") is None
    assert retrieval._normalise_url("https://127.0.0.1/admin") is None
    assert retrieval._normalise_url("https://random-blog.example/scheme") == "https://random-blog.example/scheme"
    assert retrieval._domain_tier("https://random-blog.example/scheme") == 99
    assert retrieval._domain_tier("https://department.gov.in/scheme") == 1



def test_search_rate_limit_fails_gracefully_and_caches_failure():
    calls = 0

    def handler(request):
        nonlocal calls
        calls += 1
        return httpx.Response(429, text="rate limited")

    transport = httpx.MockTransport(handler)
    first = asyncio.run(retrieval.retrieve("PM Kisan scheme", transport=transport))
    second = asyncio.run(retrieval.retrieve("PM Kisan scheme", transport=transport))

    assert first == second == []
    assert calls == 3  # Both providers and institutional fallback were attempted once.


def test_empty_search_results_return_no_sources():
    calls = 0

    def handler(request):
        nonlocal calls
        calls += 1
        return httpx.Response(200, text="<html><body>No results</body></html>",
                              headers={"content-type": "text/html"})

    found = asyncio.run(retrieval.retrieve(
        "Ayushman Bharat scheme", transport=httpx.MockTransport(handler)
    ))

    assert found == []
    assert calls == 3  # DDG government search, Google fallback, then DDG institutional fallback.


def test_government_redirect_to_untrusted_domain_is_blocked():
    calls = []

    def handler(request):
        calls.append(str(request.url))
        return httpx.Response(302, headers={"location": "https://commercial.example/collect"})

    async def fetch():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            return await retrieval._get(client, "https://department.gov.in/scheme", 2)

    result = asyncio.run(fetch())

    assert result is None
    assert len(calls) == 1


def test_volatile_scheme_queries_use_shorter_cache_freshness():
    def handler(request):
        if request.url.host == "html.duckduckgo.com":
            return httpx.Response(200, text=result_html(), headers={"content-type": "text/html"})
        return httpx.Response(200, text="<p>Official eligibility information.</p>",
                              headers={"content-type": "text/html"})

    asyncio.run(retrieval.retrieve(
        "SVMCM eligibility deadline", transport=httpx.MockTransport(handler)
    ))
    expires_at, _ = retrieval._CACHE["svmcm eligibility deadline"]
    remaining = expires_at - retrieval.time.monotonic()

    assert 19 * 60 <= remaining <= 20 * 60



def test_official_pdf_notification_is_text_extracted_with_page_numbers():
    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((72, 72), "Scholarship eligibility: family income below the notified ceiling.")
        pdf_bytes = document.tobytes()

    def handler(request):
        if request.url.host == "html.duckduckgo.com":
            return httpx.Response(
                200,
                text=result_html("https://department.gov.in/notice.pdf"),
                headers={"content-type": "text/html"},
            )
        return httpx.Response(200, content=pdf_bytes, headers={"content-type": "application/pdf"})

    found = asyncio.run(retrieval.retrieve(
        "scholarship eligibility", transport=httpx.MockTransport(handler)
    ))

    assert len(found) == 1
    assert "[Page 1]" in found[0]["excerpt"]
    assert "Scholarship eligibility" in found[0]["excerpt"]



def test_google_is_used_when_duckduckgo_has_no_results():
    def handler(request):
        if request.url.host == "html.duckduckgo.com":
            return httpx.Response(429, text="temporarily rate limited")
        if request.url.host == "www.google.com":
            return httpx.Response(
                200,
                text='<a href="https://pmkisan.gov.in/">PM-KISAN official portal</a>',
                headers={"content-type": "text/html"},
            )
        return httpx.Response(
            200, text="<html><p>PM-KISAN official beneficiary information.</p></html>",
            headers={"content-type": "text/html"},
        )

    found = asyncio.run(retrieval.retrieve(
        "PM Kisan scheme eligibility", transport=httpx.MockTransport(handler)
    ))

    assert len(found) == 1
    assert found[0]["is_official"] is True
    assert found[0]["official_url"] == "https://pmkisan.gov.in/"
    assert found[0]["page_accessed"] is True


def test_google_redirect_url_is_unwrapped_and_domain_checked():
    url = "https://www.google.com/url?q=https%3A%2F%2Fpmkisan.gov.in%2F"
    assert retrieval._normalise_url(url) == "https://pmkisan.gov.in/"



def test_personal_eligibility_details_are_removed_before_external_search():
    query = (
        "I am 19, OBC, family income ₹2,50,000 per annum; "
        "find scholarships for engineering students in West Bengal"
    )
    clean = retrieval.sanitize_search_query(query)

    assert "19" not in clean
    assert "OBC" not in clean
    assert "2,50,000" not in clean
    assert "engineering students" in clean
    assert "West Bengal" in clean


def _capture_search_queries(query):
    outbound = []

    def handler(request):
        if request.url.host in {"html.duckduckgo.com", "www.google.com"}:
            outbound.append(request.url.params.get("q", ""))
            return httpx.Response(
                200, text="<html><body>No results</body></html>",
                headers={"content-type": "text/html"},
            )
        raise AssertionError(f"Unexpected outbound host: {request.url.host}")

    found = asyncio.run(retrieval.retrieve(
        query, transport=httpx.MockTransport(handler)
    ))
    return outbound, found


def test_pipeline_outbound_search_removes_personal_eligibility_details():
    query = (
        "I'm 19 years old, an OBC student, female, my family income is "
        "₹2,50,000 per year, and I want scholarships in West Bengal."
    )

    outbound, found = _capture_search_queries(query)

    assert found == []
    assert outbound
    for sent in outbound:
        lowered = sent.lower()
        assert "19" not in sent
        assert "obc" not in lowered
        assert "female" not in lowered
        assert "2,50,000" not in sent
        assert "250000" not in sent
        assert "scholarships" in lowered
        assert "west bengal" in lowered


def test_pipeline_outbound_search_removes_phone_and_email():
    query = (
        "Find scholarships in West Bengal for students. "
        "My phone number is 9876543210 and email is ayush.private@example.com."
    )

    outbound, _ = _capture_search_queries(query)

    assert outbound
    for sent in outbound:
        assert "9876543210" not in sent
        assert "ayush.private@example.com" not in sent
        assert "example.com" not in sent
        assert "scholarships" in sent.lower()
        assert "west bengal" in sent.lower()


def test_pipeline_outbound_search_removes_government_and_bank_identifiers():
    query = (
        "Scholarship scheme in West Bengal. Aadhaar 1234 5678 9012, "
        "bank account number 1234567890123456, PAN ABCDE1234F."
    )

    outbound, _ = _capture_search_queries(query)

    assert outbound
    for sent in outbound:
        assert "1234 5678 9012" not in sent
        assert "1234567890123456" not in sent
        assert "ABCDE1234F" not in sent
        assert "scholarship" in sent.lower()
        assert "west bengal" in sent.lower()


def test_pipeline_preserves_normal_scheme_query_intent():
    query = "SVMCM scholarship eligibility in West Bengal for 2026"

    outbound, _ = _capture_search_queries(query)

    assert outbound
    assert all("svmcm" in sent.lower() for sent in outbound)
    assert all("scholarship" in sent.lower() for sent in outbound)
    assert all("west bengal" in sent.lower() for sent in outbound)
    assert all("2026" in sent for sent in outbound)


def test_pipeline_search_failure_does_not_log_or_return_private_query(caplog):
    private_query = (
        "Scholarship in West Bengal; email secret.person@example.com; "
        "phone 9876543210; account 1234567890123456"
    )

    def handler(request):
        raise httpx.ConnectError("provider unavailable", request=request)

    found = asyncio.run(retrieval.retrieve(
        private_query, transport=httpx.MockTransport(handler)
    ))

    assert found == []
    captured = caplog.text
    assert "secret.person@example.com" not in captured
    assert "9876543210" not in captured
    assert "1234567890123456" not in captured
    assert private_query not in captured

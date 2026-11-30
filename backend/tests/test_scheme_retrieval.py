import httpx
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


@pytest.mark.asyncio
async def test_retrieve_fetches_official_page_and_returns_citation_metadata():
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

    found = await retrieval.retrieve(
        "SVMCM scholarship eligibility deadline", transport=httpx.MockTransport(handler)
    )

    assert len(found) == 1
    assert found[0]["is_official"] is True
    assert found[0]["source_type"] == "official_government"
    assert found[0]["official_url"] == "https://scholarship.gov.in/schemes/example"
    assert "Students must apply before 30 June" in found[0]["excerpt"]
    assert "retrieved_at" in found[0]
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_retrieval_cache_prevents_duplicate_network_calls():
    calls = 0

    def handler(request):
        nonlocal calls
        calls += 1
        if request.url.host == "html.duckduckgo.com":
            return httpx.Response(200, text=result_html(), headers={"content-type": "text/html"})
        return httpx.Response(200, text="<p>Official information.</p>", headers={"content-type": "text/html"})

    transport = httpx.MockTransport(handler)
    first = await retrieval.retrieve("Kanyashree scheme", transport=transport)
    second = await retrieval.retrieve("Kanyashree scheme", transport=transport)

    assert first == second
    assert calls == 2


@pytest.mark.asyncio
async def test_non_scheme_chat_does_not_trigger_search():
    found = await retrieval.retrieve("Hello, how are you?")
    assert found == []


@pytest.mark.asyncio
async def test_rejects_commercial_results_and_uses_institutional_fallback():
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
        return httpx.Response(200, text="<p>Institutional scholarship information.</p>", headers={"content-type": "text/html"})

    found = await retrieval.retrieve(
        "engineering scholarship eligibility", transport=httpx.MockTransport(handler)
    )

    assert len(searches) == 2
    assert len(found) == 1
    assert found[0]["is_official"] is False
    assert found[0]["source_type"] == "institutional"
    assert found[0]["official_url"] == "https://university.ac.in/scholarships"


def test_url_allowlist_blocks_http_private_and_non_government_domains():
    assert retrieval._normalise_url("http://example.gov.in") is None
    assert retrieval._normalise_url("https://127.0.0.1/admin") is None
    assert retrieval._normalise_url("https://random-blog.example/scheme") == "https://random-blog.example/scheme"
    assert retrieval._domain_tier("https://random-blog.example/scheme") == 99
    assert retrieval._domain_tier("https://department.gov.in/scheme") == 1

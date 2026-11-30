from app.api.v1.endpoints.chat import _strip_knowledge_mirror


def test_legacy_knowledge_only_payload_is_not_mislabelled_as_uploaded_document():
    knowledge = "bundled SVMCM source"
    assert _strip_knowledge_mirror(knowledge, knowledge) == ""


def test_legacy_combined_payload_keeps_uploaded_document_separate():
    knowledge = "bundled SVMCM source"
    document = "uploaded scholarship notification"
    combined = knowledge + "\n\n" + document
    assert _strip_knowledge_mirror(combined, knowledge) == document


def test_document_context_without_bundled_knowledge_is_unchanged():
    document = "uploaded scholarship notification"
    assert _strip_knowledge_mirror(document, "") == document

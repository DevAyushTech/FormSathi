"""Deterministic merge; no second model call or paraphrasing of source text."""

from pydantic import BaseModel

from app.schemas.analysis import EvidenceSource, Extraction, Fact, RequiredDocument


def merge_facts(previous: list[Fact], incoming: list[Fact]) -> list[Fact]:
    facts = {(f.value, f.status): f for f in previous}
    for fact in incoming:
        key = (fact.value, fact.status)
        if key not in facts:
            facts[key] = fact
            continue
        target = facts[key].evidence
        ev = fact.evidence
        citations = [target, *target.additional_evidence]
        match = next(
            (
                c
                for c in citations
                if (c.page_number, c.text) == (ev.page_number, ev.text)
            ),
            None,
        )
        if match is None:
            target.additional_evidence.append(
                EvidenceSource(**ev.model_dump(exclude={"additional_evidence"}))
            )
        else:
            match.confidence = min(match.confidence, ev.confidence)
            match.verification_required |= ev.verification_required
        target.verification_required |= ev.verification_required
    return list(facts.values())


def merge_fields(target: BaseModel, incoming: BaseModel) -> None:
    for field in type(target).model_fields:
        facts = getattr(incoming, field)
        if facts:
            setattr(target, field, merge_facts(getattr(target, field) or [], facts))


def document_key(doc: RequiredDocument) -> tuple:
    # Do not associate different conditions/authorities with the wrong document.
    return tuple(
        tuple(sorted({(f.value, f.status) for f in getattr(doc, field) or []}))
        for field in type(doc).model_fields
    )


def merge(target: Extraction | None, incoming: Extraction) -> Extraction:
    if target is None:
        target = Extraction(
            identification={},
            eligibility={},
            application={},
            required_documents=None,
            other_information=None,
        )
    for name in ("identification", "eligibility", "application"):
        merge_fields(getattr(target, name), getattr(incoming, name))
    if incoming.other_information:
        target.other_information = merge_facts(
            target.other_information or [], incoming.other_information
        )
    if incoming.required_documents:
        documents = {document_key(d): d for d in target.required_documents or []}
        for doc in incoming.required_documents:
            key = document_key(doc)
            if key in documents:
                merge_fields(documents[key], doc)
            else:
                documents[key] = doc
        target.required_documents = list(documents.values())
    # Different thresholds/deadlines may be contradictions OR qualifications.
    # Keep all versions and flag for review rather than deciding that question.
    for variants in (
        target.eligibility.minimum_age,
        target.eligibility.maximum_age,
        target.eligibility.annual_family_income_limit,
        target.application.deadline,
        target.application.renewal_deadline,
    ):
        if variants and len({f.value for f in variants}) > 1:
            for fact in variants:
                fact.evidence.verification_required = True
    return target

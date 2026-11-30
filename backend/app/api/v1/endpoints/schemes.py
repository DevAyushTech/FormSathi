"""Public catalog of official government scheme portals."""

import httpx
from fastapi import APIRouter, HTTPException

from app.config import settings


router = APIRouter(prefix="/schemes", tags=["Scheme discovery"])


@router.get("/catalog")
def catalog(q: str | None = None, category: str | None = None, limit: int = 20):
    if not settings.supabase_url or not settings.supabase_anon_key:
        raise HTTPException(
            503, detail="Official source catalog is not configured."
        )
    params = {
        "select": (
            "id,title,description,official_url,source_owner,categories,"
            "keywords,verified_at"
        ),
        "is_active": "eq.true",
        "order": "title.asc",
        "limit": str(min(max(limit, 1), 50)),
    }
    if category:
        params["categories"] = "cs.{" + category + "}"
    try:
        with httpx.Client(timeout=15) as client:
            response = client.get(
                settings.supabase_url.rstrip() + "/rest/v1/scheme_sources",
                params=params,
                headers={
                    "apikey": settings.supabase_anon_key,
                    "Authorization": "Bearer " + settings.supabase_anon_key,
                },
            )
        if response.status_code >= 400:
            raise HTTPException(
                502, detail="Source catalog query failed."
            )
        items = response.json()
    except httpx.HTTPError:
        raise HTTPException(
            503, detail="Source catalog temporarily unavailable."
        ) from None
    if q:
        terms = [term.lower() for term in q.split() if len(term) > 2]
        items = [
            item
            for item in items
            if any(
                term
                in (
                    item["title"]
                    + " "
                    + item["description"]
                    + " "
                    + " ".join(item.get("keywords", []))
                    + " "
                    + " ".join(item.get("categories", []))
                ).lower()
                for term in terms
            )
        ]
    return {
        "items": items,
        "count": len(items),
        "disclaimer": (
            "These are official source portals. Verify current eligibility, "
            "deadlines, documents and application details on the source website."
        ),
    }

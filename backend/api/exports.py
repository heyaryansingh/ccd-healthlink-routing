"""Export endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse

from .deps import refresh_exports
from services import get_repository

router = APIRouter()


@router.get("")
def list_exports():
    repo = get_repository()
    return {
        "vendor_feeds": repo.list_exports("vendor_feeds"),
        "picklists": repo.list_exports("picklists"),
        "manifests": repo.list_exports("manifests"),
    }


@router.get("/vendor-feeds")
def get_vendor_feeds(format: str = Query(default="json", pattern="^(json|csv)$")):
    exports = refresh_exports()
    if format == "csv":
        return PlainTextResponse(exports["csv"]["vendor_feeds"], media_type="text/csv")
    return {"vendor_feeds": exports["vendor_feeds"]}


@router.get("/picklists")
def get_picklists(format: str = Query(default="json", pattern="^(json|csv)$")):
    exports = refresh_exports()
    if format == "csv":
        return PlainTextResponse(exports["csv"]["picklist"], media_type="text/csv")
    return {"picklist": exports["picklist"]}


@router.get("/manifests")
def get_manifests(format: str = Query(default="json", pattern="^(json|csv)$")):
    exports = refresh_exports()
    if format == "csv":
        return PlainTextResponse(exports["csv"]["manifest"], media_type="text/csv")
    return {"manifest": exports["manifest"]}


@router.get("/vendor-feeds/{feed_id}/download")
def download_vendor_feed(feed_id: str, format: str = Query(default="json", pattern="^(json|csv)$")):
    exports = refresh_exports()
    feed = next((item for item in exports["vendor_feeds"] if item.feed_id == feed_id), None)
    if not feed:
        raise HTTPException(status_code=404, detail=f"Vendor feed {feed_id} not found")
    if format == "csv":
        lines = [
            row
            for row in exports["csv"]["vendor_feeds"].splitlines()
            if row.startswith("feed_id") or f"{feed_id}," in row
        ]
        return PlainTextResponse("\n".join(lines), media_type="text/csv")
    return feed

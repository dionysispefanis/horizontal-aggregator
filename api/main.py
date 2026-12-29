from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from api import repository
from api.schemas import (
    FiltersResponse,
    ProfileDetail,
    ProfilePage,
    SimilarResponse,
    StatsResponse,
)

app = FastAPI(title="Horizontal Aggregator API")

# Lets the React dev server (Vite, port 5173) call this API from the browser.
# Only these origins and only GET requests are allowed.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


# Simple liveness check
@app.get("/health")
def health():
    return {"status": "ok"}


# Lists profiles with pagination, filters, free-text search and sorting
@app.get("/profiles", response_model=ProfilePage)
def list_profiles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    profile_type: Literal["sme", "young_entrepreneur", "freelancer"] | None = None,
    source: str | None = None,
    industry: str | None = None,
    region: str | None = None,
    skill: str | None = None,
    q: str | None = Query(None, min_length=2, max_length=100),
    sort: Literal["id", "name", "recent"] = "id",
):
    items, total = repository.list_profiles(
        page, page_size, profile_type, source, industry, region, skill, q, sort
    )
    return {"items": items, "total": total, "page": page, "page_size": page_size}


# Values for the filter dropdowns of the UI
@app.get("/filters", response_model=FiltersResponse)
def get_filters():
    return repository.get_filters()


# Numbers for the Analytics page
@app.get("/stats", response_model=StatsResponse)
def get_stats():
    return repository.get_stats()


# Returns one profile, or 404 if the id does not exist
@app.get(
    "/profiles/{profile_id}",
    response_model=ProfileDetail,
    responses={404: {"description": "Profile not found"}},
)
def get_profile(profile_id: int):
    profile = repository.get_profile(profile_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


# Returns up to 10 profiles similar to the given one (empty list if the
# ML job has not produced results for it), or 404 if the id does not exist
@app.get(
    "/profiles/{profile_id}/similar",
    response_model=SimilarResponse,
    responses={404: {"description": "Profile not found"}},
)
def get_similar_profiles(profile_id: int):
    if repository.get_profile(profile_id) is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return {"items": repository.get_similar(profile_id)}
from fastapi import FastAPI, HTTPException

from api import repository
from api.schemas import ProfileDetail

# The API application. The title and description appear on the Swagger page
app = FastAPI(
    title="Horizontal Aggregator API",
    description="Search and explore profiles of SMEs, young entrepreneurs and freelancers",
)


# Health check: lets us see that the API is running
@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


# Returns one profile by id, or 404 if it does not exist
@app.get("/profiles/{profile_id}", response_model=ProfileDetail)
def get_profile(profile_id: int):
    profile = repository.get_profile(profile_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile
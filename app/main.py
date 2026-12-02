from fastapi import FastAPI, HTTPException, Query

from .models import Proverb, ProverbPage, TagCount
from .repository import ProverbRepository

app = FastAPI(
    title="Turkish Proverbs API",
    description=(
        "Turkish proverbs with literal translations, English equivalents and explanations. "
        "Search works with or without Turkish characters."
    ),
    version="1.0.0",
)

repository = ProverbRepository.from_file()


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/proverbs", response_model=ProverbPage, tags=["proverbs"])
def list_proverbs(
    q: str | None = Query(None, description="Search in Turkish or English, e.g. 'patience' or 'dost'."),
    tag: str | None = Query(None, description="Filter by tag, e.g. 'friendship'."),
    has_equivalent: bool | None = Query(None, description="Only proverbs with (or without) an English equivalent."),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> ProverbPage:
    results = repository.search(query=q, tag=tag, has_equivalent=has_equivalent)
    return ProverbPage(total=len(results), limit=limit, offset=offset, items=results[offset : offset + limit])


@app.get("/proverbs/random", response_model=Proverb, tags=["proverbs"])
def random_proverb(tag: str | None = Query(None, description="Pick only from this tag.")) -> Proverb:
    proverb = repository.random(tag=tag)
    if proverb is None:
        raise HTTPException(status_code=404, detail=f"No proverbs found with tag '{tag}'")
    return proverb


@app.get("/proverbs/{proverb_id}", response_model=Proverb, tags=["proverbs"])
def get_proverb(proverb_id: int) -> Proverb:
    proverb = repository.get(proverb_id)
    if proverb is None:
        raise HTTPException(status_code=404, detail=f"Proverb {proverb_id} not found")
    return proverb


@app.get("/tags", response_model=list[TagCount], tags=["proverbs"])
def list_tags() -> list[TagCount]:
    return repository.tags()

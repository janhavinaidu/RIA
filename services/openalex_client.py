import requests

WORKS_URL = "https://api.openalex.org/works"
AUTHORS_URL = "https://api.openalex.org/authors"


def _safe_get(params: dict, base_url: str = WORKS_URL):
    try:
        resp = requests.get(base_url, params=params, timeout=15)
        resp.raise_for_status()
        return resp.json().get("results", [])
    except Exception as e:
        return {"error": "openalex_fetch_failed", "reason": str(e), "params": params, "base_url": base_url}


def fetch_topic_publications(topic, per_page=20):
    params = {
        "search": topic,
        "per-page": per_page
    }
    return _safe_get(params, base_url=WORKS_URL)


def fetch_author_identity(author_name: str):
    """Resolve an author name to an OpenAlex author id."""
    params = {
        "search": author_name,
        "per-page": 1,
        "sort": "cited_by_count:desc"
    }
    result = _safe_get(params, base_url=AUTHORS_URL)
    if isinstance(result, dict) and result.get("error"):
        return result
    if not result:
        return {"error": "author_not_found", "reason": f"No author result for '{author_name}'"}
    author = result[0]
    return {
        "id": author.get("id"),
        "display_name": author.get("display_name")
    }


def fetch_author_publications(author_name, per_page=20):
    identity = fetch_author_identity(author_name)
    if isinstance(identity, dict) and identity.get("error"):
        return identity

    author_id = identity.get("id")
    if author_id:
        params = {
            "filter": f"authorships.author.id:{author_id}",
            "per-page": per_page,
            "sort": "publication_year:desc"
        }
        return _safe_get(params, base_url=WORKS_URL)

    # Fallback to name search
    safe_name = f'"{author_name}"' if " " in author_name else author_name
    params = {
        "filter": f"authorships.author.display_name.search:{safe_name}",
        "per-page": per_page
    }
    return _safe_get(params, base_url=WORKS_URL)

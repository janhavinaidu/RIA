import requests

def fetch_pubmed_ids(topic, retmax=10):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    params = {
        "db": "pubmed",
        "term": topic,
        "retmode": "json",
        "retmax": retmax
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()["esearchresult"]["idlist"]

    except Exception as e:
        # Fail gracefully
        return {
            "error": "PubMed fetch failed",
            "reason": str(e)
        }

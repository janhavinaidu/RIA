from collections import Counter, defaultdict
from typing import List, Mapping

import pandas as pd


def summarize_openalex_records(openalex_data: List[Mapping], limit: int = 30) -> pd.DataFrame:
    """Create a clean table view of OpenAlex works."""
    rows = []
    for work in openalex_data[:limit]:
        rows.append(
            {
                "Title": work.get("display_name") or work.get("title") or "Untitled",
                "Year": work.get("publication_year"),
                "Citations": work.get("cited_by_count"),
                "Venue": work.get("host_venue", {}).get("display_name")
                if isinstance(work.get("host_venue"), dict)
                else "",
            }
        )

    return pd.DataFrame(rows)


def build_year_trend_df(openalex_data: List[Mapping]) -> pd.DataFrame:
    """Aggregate publication counts by year for charting."""
    years = [work.get("publication_year") for work in openalex_data if work.get("publication_year")]
    counts = Counter(years)
    data = [{"Year": year, "Publications": count} for year, count in sorted(counts.items())]
    return pd.DataFrame(data)


def build_citations_trend_df(openalex_data: List[Mapping]) -> pd.DataFrame:
    """Aggregate total citations per year."""
    year_citations = defaultdict(int)
    for work in openalex_data:
        year = work.get("publication_year")
        cites = work.get("cited_by_count") or 0
        if year:
            year_citations[year] += cites
    data = [{"Year": year, "Citations": cites} for year, cites in sorted(year_citations.items())]
    return pd.DataFrame(data)


def build_top_venues_df(openalex_data: List[Mapping], top_n: int = 8) -> pd.DataFrame:
    """Build top venues frequency table."""
    venue_counter = Counter()
    for work in openalex_data:
        venue = None
        if isinstance(work.get("host_venue"), dict):
            venue = work["host_venue"].get("display_name")
        if venue:
            venue_counter[venue] += 1

    data = [{"Venue": venue, "Papers": count} for venue, count in venue_counter.most_common(top_n)]
    return pd.DataFrame(data)


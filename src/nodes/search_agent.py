from ..state import JobSearchState


def search_agent(state: JobSearchState) -> dict:
    """Job search agent placeholder with a bounded retry counter."""
    return {"search_attempts": state.get("search_attempts", 0) + 1}

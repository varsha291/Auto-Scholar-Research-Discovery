from utils.arxiv_fetcher import fetch_papers


def get_research_papers(topic, max_results=5):
    """Return research papers for a topic using Semantic Scholar first."""
    return fetch_papers(topic, max_results=max_results)

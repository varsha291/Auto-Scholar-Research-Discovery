import requests


SEMANTIC_SCHOLAR_URL = "https://api.semanticscholar.org/graph/v1/paper/search"

FALLBACK_DEMO_PAPERS = [
    {
        "title": "Towards Trustworthy Agentic AI: A Comprehensive Survey of Safety, Robustness, Privacy, and System Security",
        "authors": ["Aarav Mehta", "Priya Raman", "Elena Brooks"],
        "abstract": (
            "This demo paper surveys the safety and reliability risks that emerge when "
            "large language models act as autonomous agents. It discusses robustness, "
            "privacy leakage, tool misuse, and system security as connected research "
            "gaps rather than isolated problems. The work highlights the need for "
            "auditing, guardrails, and evaluation benchmarks for trustworthy agentic AI."
        ),
        "year": 2025,
        "citations": 42,
        "url": "https://www.semanticscholar.org/search?q=Towards%20Trustworthy%20Agentic%20AI",
        "source": "Demo Dataset",
    },
    {
        "title": "Agentic RAG Systems for Real-Time Financial Decision Making",
        "authors": ["Maya Chen", "Rohan Iyer"],
        "abstract": (
            "This demo paper explores retrieval-augmented generation systems that use "
            "agentic planning for time-sensitive financial analysis. It describes how "
            "LLMs can coordinate retrieval, validation, and decision support over live "
            "market and research signals. The paper also identifies open challenges in "
            "latency, hallucination control, compliance, and human oversight."
        ),
        "year": 2025,
        "citations": 27,
        "url": "https://www.semanticscholar.org/search?q=Agentic%20RAG%20Systems%20for%20Real-Time%20Financial%20Decision%20Making",
        "source": "Demo Dataset",
    },
    {
        "title": "LLM-Based Multi-Agent Decision-Making: Challenges and Future Directions",
        "authors": ["Samira Patel", "Jonas Weber", "Nikhil Rao"],
        "abstract": (
            "This demo paper examines how multiple LLM agents can collaborate, debate, "
            "and divide tasks during complex decision-making workflows. It focuses on "
            "coordination failures, inconsistent reasoning, evaluation difficulty, and "
            "the risk of amplified errors across agent teams. Future directions include "
            "better memory systems, transparent protocols, and stronger benchmarks."
        ),
        "year": 2024,
        "citations": 35,
        "url": "https://www.semanticscholar.org/search?q=LLM-Based%20Multi-Agent%20Decision-Making",
        "source": "Demo Dataset",
    },
    {
        "title": "SCIGENT: Multi-Agent for End-to-End Question Answering on Scientific Knowledge Graph",
        "authors": ["Leah Stein", "Karthik Menon"],
        "abstract": (
            "This demo paper presents a multi-agent question answering workflow over "
            "scientific knowledge graphs. Specialized agents retrieve entities, inspect "
            "relations, summarize evidence, and compose answers grounded in scholarly "
            "resources. The paper emphasizes research discovery, citation grounding, "
            "and gaps in evaluating graph-based scientific reasoning."
        ),
        "year": 2025,
        "citations": 18,
        "url": "https://www.semanticscholar.org/search?q=SCIGENT%20Multi-Agent%20Scientific%20Knowledge%20Graph",
        "source": "Demo Dataset",
    },
    {
        "title": "Knowledge Discovery from Scholarly Resources Using Large Language Model and Knowledge Graph",
        "authors": ["Fatima Alvi", "Daniel Kim", "Isha Nair"],
        "abstract": (
            "This demo paper studies how large language models and knowledge graphs can "
            "work together to discover patterns across scholarly resources. It describes "
            "pipelines for extracting concepts, linking evidence, and generating research "
            "gap hypotheses. The paper also discusses limitations around provenance, "
            "bias, incomplete metadata, and reproducible literature discovery."
        ),
        "year": 2024,
        "citations": 31,
        "url": "https://www.semanticscholar.org/search?q=Knowledge%20Discovery%20Scholarly%20Resources%20LLM%20Knowledge%20Graph",
        "source": "Demo Dataset",
    },
]


def _fallback_demo_papers(error):
    print(f"Semantic Scholar error: {error}")
    print("Paper API unavailable. Using fallback demo dataset.")
    return [paper.copy() for paper in FALLBACK_DEMO_PAPERS]


def fetch_papers(topic, max_results=5):
    """Fetch research papers from Semantic Scholar, with demo data as fallback."""

    params = {
        "query": topic,
        "limit": max_results,
        "fields": "title,authors,abstract,year,citationCount,url",
    }

    headers = {
        "User-Agent": "AutoScholar-ResearchProject/1.0",
    }

    try:
        response = requests.get(
            SEMANTIC_SCHOLAR_URL,
            params=params,
            headers=headers,
            timeout=30,
        )

        if response.status_code == 429:
            return _fallback_demo_papers("HTTP 429 rate limit")

        response.raise_for_status()

        data = response.json()
        results = data.get("data", [])

        if not results:
            return _fallback_demo_papers("empty results")

        papers = []

        for paper in results:
            papers.append(
                {
                    "title": paper.get("title", "Untitled"),
                    "authors": [
                        author.get("name", "Unknown")
                        for author in paper.get("authors", [])
                    ],
                    "abstract": paper.get("abstract") or "Abstract not available.",
                    "year": paper.get("year") or "N/A",
                    "citations": paper.get("citationCount") or 0,
                    "url": paper.get("url") or "",
                    "source": "Semantic Scholar",
                }
            )

        return papers

    except requests.exceptions.Timeout as error:
        return _fallback_demo_papers(error)

    except requests.exceptions.ConnectionError as error:
        return _fallback_demo_papers(error)

    except requests.exceptions.RequestException as error:
        return _fallback_demo_papers(error)

    except Exception as error:
        return _fallback_demo_papers(error)

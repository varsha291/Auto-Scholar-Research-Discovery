from utils.gemini_helper import generate_text


def generate_literature_review(topic, papers):
    """Generate a literature review from retrieved paper abstracts."""
    if not papers:
        return "No papers were found to generate a literature review."

    paper_notes = []
    for index, paper in enumerate(papers, start=1):
        authors = ", ".join(paper.get("authors", []))
        paper_notes.append(
            f"""
Paper {index}
Title: {paper.get("title", "Untitled")}
Authors: {authors}
Abstract: {paper.get("abstract", "No abstract available.")}
""".strip()
        )

    prompt = f"""
You are an academic research assistant.

Write a concise literature review for the research topic: "{topic}".

Use only the paper information below.

The literature review must:
- Summarize the papers
- Identify common themes
- Highlight important findings

Paper information:
{chr(10).join(paper_notes)}
""".strip()

    return generate_text(prompt)

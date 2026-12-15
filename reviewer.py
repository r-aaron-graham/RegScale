"""Extract a single, verifiable clause from a local sample policy."""

from pathlib import Path
import re

from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator

app = FastAPI(title="Policy clause lookup")
SOURCE = "sample_data/sample_policy.txt"
POLICY = Path(__file__).parent / SOURCE
CONTROL = re.compile(r"\b[a-z]{2}-\d+\b(?:\s*\(\d+\)|[.-]\d+)?", re.I)
STOP = set("a an and are be by do does for how in is it of on or should the to what when who with".split())


class Query(BaseModel):
    question: str = Field(min_length=1, max_length=1000)

    @field_validator("question")
    @classmethod
    def require_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Enter a question")
        return value


def terms(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOP


def lookup(question: str, policy_text: str) -> dict:
    """Require a supported control and a unique best match for detailed queries."""
    empty = {"answer": None, "sources": []}
    lines = policy_text.splitlines()
    control = next((line.removeprefix("Control: ").strip() for line in lines
                    if line.startswith("Control: ")), "")
    identifiers = CONTROL.findall(question)
    if len(identifiers) != 1 or identifiers[0].casefold() != control.casefold():
        return empty

    clauses = [(i, line[2:]) for i, line in enumerate(lines, 1) if line.startswith("- ")]
    if not clauses:
        return empty

    topic = terms(CONTROL.sub(" ", question))
    if topic <= {"control", "policy", "overview", "describe", "explain"}:
        number, excerpt = clauses[0]
    else:
        ranked = [(len(topic & terms(text)), i, text) for i, text in clauses]
        ranked.sort(reverse=True)
        score, number, excerpt = ranked[0]
        if score < 2 or (len(ranked) > 1 and score == ranked[1][0]):
            return empty

    return {"answer": excerpt, "sources": [SOURCE],
            "citation": {"control": control, "line": number}}


@app.post("/query")
def query(request: Query):
    return lookup(request.question, POLICY.read_text(encoding="utf-8"))

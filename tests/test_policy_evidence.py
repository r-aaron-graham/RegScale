"""Check returned text against its actual line in the unmodified policy."""

import pytest
from fastapi.testclient import TestClient

from reviewer import POLICY, SOURCE, app, lookup


@pytest.fixture
def client():
    with TestClient(app) as session:
        yield session


@pytest.mark.parametrize(("question", "line"), [
    ("What is AC-2?", 9),
    ("ac-2 management approval", 10),
    ("AC-2 accounts not used for 90 days", 11),
    ("AC-2 temporary accounts expiration", 12),
    ("Who performs AC-2 quarterly reviews?", 15),
    ("AC-2 manager sign-off", 16),
    ("How long is AC-2 review evidence retained?", 17),
])
def test_verbatim_clause_and_locator(client, question, line):
    response = client.post("/query", json={"question": question})
    assert response.status_code == 200
    expected = POLICY.read_text(encoding="utf-8").splitlines()[line - 1]
    assert response.json() == {
        "answer": expected.removeprefix("- "),
        "sources": [SOURCE],
        "citation": {"control": "AC-2", "line": line},
    }


@pytest.mark.parametrize("question", [
    "Compare AC-2 and AC-3", "AC-2(1)", "AC-2.1", "AC-20",
    "review evidence", "AC-2 warranty period", "AC-2 user accounts",
    "AC-2 quarterly", "AC-2 and IA-2",
])
def test_unknown_ambiguous_or_weak_request(client, question):
    response = client.post("/query", json={"question": question})
    assert response.json() == {"answer": None, "sources": []}


def test_control_and_location_come_from_source():
    text = "Control: ZZ-7\n\n- One fictional clause."
    assert lookup("ZZ-7", text)["citation"] == {"control": "ZZ-7", "line": 3}
    assert lookup("AC-2", text)["answer"] is None
    assert lookup("ZZ-7", "Control: ZZ-7")["answer"] is None


@pytest.mark.parametrize("question", ["", "  ", "x" * 1001])
def test_invalid_question(client, question):
    assert client.post("/query", json={"question": question}).status_code == 422

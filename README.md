# RegScale | Policy clause retrieval

A question about how long to keep review evidence and a question about who reviews accounts both mention AC-2. Returning the same paragraph for both would give the reader a valid source and the wrong evidence.

This independent FastAPI prototype retrieves an exact clause from a [fictional account policy](sample_data/sample_policy.txt). A match includes the file, control ID and line number. Ambiguous requests return no answer. The demo runs locally without credentials.

[Retrieval logic](reviewer.py) · [Evidence tests](tests/test_policy_evidence.py) · [Applied AI portfolio](https://github.com/r-aaron-graham/AI-ML-Portfolio)

## Run the example

Use a Python 3.12 virtual environment. The pinned constraints target Linux.

```sh
python -m pip install -c requirements.lock -r requirements-dev.txt
python -m uvicorn reviewer:app --host 127.0.0.1 --port 8000
```

In another terminal, send a question or open [the local API docs](http://127.0.0.1:8000/docs).

```sh
curl -sS http://127.0.0.1:8000/query -H 'Content-Type: application/json' -d '{"question":"How long is AC-2 review evidence retained?"}'
```

```json
{
  "answer": "Review evidence must be retained for a minimum of one year for audit purposes.",
  "sources": ["sample_data/sample_policy.txt"],
  "citation": {"control": "AC-2", "line": 17}
}
```

| Try this question | Expected evidence |
| --- | --- |
| What is AC-2? | [Opening policy clause](sample_data/sample_policy.txt#L9) |
| Who performs AC-2 quarterly reviews? | [Responsible team](sample_data/sample_policy.txt#L15) |
| AC-2 temporary accounts expiration | [Expiration rule](sample_data/sample_policy.txt#L12) |
| AC-2 user accounts | Two clauses tie. The API abstains. |
| Compare AC-2 and AC-3 | The sample covers one control. The API abstains. |

## How matching works

The API reads the control ID from the source. A general lookup returns its first clause. A detailed query must include one supported control and match at least two distinct terms in a unique top-ranked bullet. Ties and weak matches produce `{"answer":null,"sources":[]}`. Blank input and questions over 1,000 characters return HTTP 422.

This lexical rule can miss paraphrases and select an irrelevant clause when terms overlap. The sample describes an illustrative internal policy. Its time periods are specific to that file. The optional vector store and model integration sketches are separate from this API.

## Deployment verification

```sh
python -m pytest -q
python -m pip check
docker build -t reviewer-smoke .
docker run --rm -p 127.0.0.1:8000:8000 reviewer-smoke
```

Stop the local server before launching Docker. CI checks both the cited response and abstention in the container. Shared deployment would require authenticated callers, document access controls, versioned sources and monitoring. See [SECURITY.md](SECURITY.md).

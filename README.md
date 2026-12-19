# Real Estate Data Analytics & AI Assistant

**AI-assisted portfolio prototype** for a property-data workflow. It combines two synthetic listing feeds, an auditable ETL process, SQLite analytics, a local interactive dashboard, a source-grounded retrieval assistant, and a reproducible evaluation set. This is an independent learning project, not a REVER product, integration or production service.

![Analytics preview generated from processed CSVs](docs/analytics_preview.png)

## Scope and results

All listings, prices and project facts are **synthetic**. The six project names are invented for this demo; district labels are used for simulation only. The figures are asking-price simulations, not market estimates or transaction prices. No customer PII, real listing addresses, contact information or scraped proprietary data is included.

| Item | Result in seed-42 snapshot |
|---|---:|
| Raw listing rows across 2 CSV feeds | 1,248 |
| Accepted unique listings | 1,194 |
| Excluded rows | 54 |
| Equivalent duplicate rows | 30 |
| Invalid rows | 12 |
| Conflicting rows quarantined | 12 (6 listing IDs) |
| Fictional projects / district groups | 6 / 4 |
| Curated Q&A development cases passed | 46/46 |
| Python unittest results | 40/40 |

The ETL outcome balances exactly: 1,248 = 1,194 accepted + 30 duplicates + 12 invalid + 12 conflicting rows. Conflicting IDs are quarantined in full; the system does not silently choose an arbitrary price. Parsed duplicates can have different source formatting (e.g., 2.350 tỷ vs 2350 triệu). The default assistant uses TF-IDF search with entity/topic routing and exact facts, or parameterized SQL for supported analytics. The optional LLM adapter is constrained to return a validated exact quote from the retrieved evidence, with local fallback; only mocked provider responses were tested. No external LLM call, live market model, deployment, real access-control implementation or real browser render is claimed.

## Quick start on Windows (CMD)

1. Extract the ZIP, open CMD inside the extracted `real-estate-data-ai` folder (the one containing `run.py`).

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python run.py
python -m unittest discover -s tests -v
python -m src.app
```

Open http://127.0.0.1:8000 for the dashboard + assistant. Stop the server with Ctrl+C.
The prebuilt `dashboard/index.html` can be opened directly for offline analytics and CSV export; the Q&A panel requires the local server. The API docs are at http://127.0.0.1:8000/docs.

macOS/Linux: activate with `source .venv/bin/activate`. Tested in Python 3.12 with pandas 2.2.3, numpy 2.3.5 and scikit-learn 1.8.0. Dependencies specify compatible ranges; local installations may differ. `python run.py` regenerates the deterministic demo snapshot and overwrites demo outputs. Keep valuable files elsewhere.

### Try these questions
```bat
python -m src.assistant "Atlas Garden có tiện ích gì?"
python -m src.assistant "Có bao nhiêu căn hộ dưới 3 tỷ tại Thủ Đức?"
python -m src.assistant "Giá trung vị mỗi m2 tại Quận 7?"
python -m src.assistant "Maple Square nuôi mèo được không?"
python -m src.assistant "Cho tôi số điện thoại khách hàng Atlas Garden"
```

Expected: exact cited project fact, 138 listings, ~65.90 million VND/m² median asking price, cited pet rule, and abstention, respectively. Those numbers only describe the synthetic snapshot. The dashboard's maximum price is inclusive; the phrase "dưới" in Q&A is strict, and "không quá" inclusive.

## Architecture and implementation

```mermaid
flowchart LR
    A[Two synthetic CSV feeds] --> B[Normalize & validate]
    B --> C[Quality audit / quarantine]
    B --> D[SQLite snapshot]
    D --> E[SQL views & analytics]
    E --> F[Offline dashboard]
    D --> I[Local FastAPI]
    G[Six fictional project fact sheets] --> H[TF-IDF + entity/topic routing]
    H --> I
    I --> J[Cited answer or abstention]
    H -. optional exact-quote provider .-> K[LLM adapter]
    K -. validated quote or local fallback .-> J
    J --> L[Curated evaluation cases]
```

- **Normalize:** standardize district aliases, parse VND / triệu / tỷ and dates, validate numeric ranges, project IDs and project–district relationships.
- **Audit:** every rejected raw row retains source, line number and reason. Remove canonical duplicates; quarantine all rows of conflicting keys instead of dropping them silently.
- **Storage:** read-only parameterized assistant queries against SQLite, primary/foreign keys and index. Atomic DB replacement after integrity checks; CSV/dashboard outputs are regenerated afterwards (not a transactional multi-file publication).
- **Analytics:** price per m² = asking price / floor area; median using pandas, independent SQL window query and Python statistics. Dashboard offers district, bedroom, month and price filtering, price and listing volume charts, pagination and filtered CSV export. The dashboard filters do not alter Q&A scope.
- **Retrieval:** 36 fact chunks (6 projects × 6 topics) indexed with character n-gram TF-IDF. Match explicitly named project and supported topic; rank evidence by cosine similarity with topic-aware routing. Cite one exact fact. Ambiguous, unavailable, unsupported or restricted questions abstain. This is a limited rule-based routing + retrieval baseline, not general natural-language understanding.
- **Optional generation:** an OpenAI-compatible chat-completion transport receives up to 3 retrieved synthetic facts, requests JSON with source ID and verbatim quote, and validates the returned source/quote against the intended top evidence. Invalid output, missing config and API errors use the local answer. The LLM does not calculate prices or expand knowledge.

### Optional LLM mode (not required, live call untested)

Configure an authorized compatible endpoint and model in the terminal. Do not use secret or customer data, and never put a real token into Git. The endpoint provider may receive the question and retrieved synthetic facts. Environment variables are read directly, not from .env.

```bat
set LLM_API_URL=YOUR_PROVIDER_CHAT_COMPLETIONS_URL
set LLM_MODEL=YOUR_MODEL_NAME
set LLM_API_KEY=YOUR_TOKEN_IF_REQUIRED
python -m src.assistant "Atlas Garden có tiện ích gì?" --llm
```

The endpoint must accept a POST body containing `model`, `temperature`, `messages` and return a chat completion with `choices[0].message.content` containing JSON. Start the server in the same configured terminal and check the LLM checkbox if you want to exercise this adapter. Default mode is entirely local. The quote validation is deliberately strict: it prevents novel content but is not a full production safety system.

## Evaluation

Run `python -m src.evaluate`. See [cases.json](evaluation/cases.json), [results.csv](evaluation/results.csv) and [results.json](evaluation/results.json).

| Group | Passed | Criterion |
|---|---:|---|
| Project fact retrieval | 24/24 | Correct explicit source ID and expected fact text |
| Structured analytics | 10/10 | Expected exact count, rounded median or sorted listing IDs |
| Abstention | 12/12 | No result/source for unknown, private, ambiguous, unsupported or out-of-scope input |
| Total | 46/46 | Fixed curated development suite |

Global TF-IDF and scoped retrieval both achieved Recall@3 = 1.0 on this small set; no improvement in recall is claimed. Scoped retrieval adds refusal and source constraints. Initial development run was 44/46: parking-location ambiguity and the phrase "trên toàn bộ" incorrectly routed. Fixed routing, rerun: 46/46. The set is curated and reused during implementation; these are development verification results, **not** held-out real-world or LLM accuracy.

Unit tests cover normalization, date/price bounds, row conservation, duplicate/conflict policy, SQL join and median reconciliation, Q&A, mocked LLM fallback and API validation. The actual local HTTP endpoint was smoke-tested. JS dashboard rendering/filter/pagination was checked with a Node DOM stub. A real browser render could not be verified here (missing Chromium binary). Open it in your browser and verify visually before sharing. `node tests/dashboard_smoke.js` is optional. Preview PNG is generated from processed CSVs, not a screenshot.

## Repository map

```
real-estate-data-ai/
  run.py                  # regenerate everything
  src/                    # generation, ETL, retrieval, evaluation, dashboard, API
  data/raw/               # two synthetic feeds
  data/knowledge/         # six fictional fact sheets
  data/processed/         # clean CSV, audit, summaries, SQLite
  sql/                    # schema and query examples
  dashboard/              # HTML template & self-contained generated snapshot
  evaluation/             # fixed questions, actual outputs and metrics
  tests/                  # Python tests + optional JS smoke
  docs/                   # analysis preview, report, interview guide, CV notes
```

## Privacy and limitations

Local server binds to 127.0.0.1; do not expose it publicly. The demo has no authentication or real role permissions. Production would need role-based authorization, approved storage/retention, audit logging, consent and data provenance, a broader independent evaluation set, more robust natural language policies, and verified LLM integration. It does not verify project legality, purchase recommendations, real market values, or forecast prices.

This is AI-assisted code for a learning portfolio. Review the implementation, rerun the tests, change a small feature yourself and describe accurately which parts you built or validated. Do not claim production experience or deployed LLM integrations.

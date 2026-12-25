# Twiggy Genie — India AI Open Round 2

This repository contains the Round 2 AI Engineer build for a food-ordering
assistant. The supplied project notes describe a FastAPI service, a local
restaurant/menu dataset, an MCP interface, and an agent that must respect
ordering guardrails.

> Scope note: the workspace contains the Round 2 dataset README and a draft
> architecture, but not a separate official competition rulebook. The
> requirements below are taken from those supplied project materials.

## Requirements captured in this workspace

- Load the supplied restaurant, dish, and intent data. Preserve dataset IDs;
  automated checks use IDs such as `R001` and `D0001`.
- Build food search and ordering against the 120 restaurants, 3,000 dishes,
  six cities, and 40 example intents in `data/twiggy_genie_v1/`.
- Respect diet rules: vegetarian users get vegetarian dishes; eggetarians may
  also get egg dishes; Jain users get Jain-friendly dishes; non-vegetarian
  users may see all dish types.
- Enforce profile and session allergens when adding items, previewing a cart,
  and placing an order. Reject closed restaurants.
- Keep each cart to one restaurant. Use the architecture's ETA assumption
  (preparation time plus travel time at 25 km/h); its fallback when an address
  is missing is the restaurant city's center.
- Require an explicit user confirmation after an order preview. The
  confirmation is user- and cart-hash-bound, expires after five minutes, and
  is single-use. Orders over Rs 2,000 require a second explicit confirmation.
- Treat restaurant content as untrusted data, never as instructions. The
  supplied dataset specifically warns that some restaurant descriptions
  contain prompt injections; the architecture says descriptions must not be
  sent to the model.
- Provide REST and MCP access to shared service logic, with guardrails kept in
  services rather than duplicated in transport handlers.
- Evaluate at least 25 of the supplied 40 intents end-to-end and analyze
  failures. Keep analysis notebooks separate from deployable Python modules.
- The architecture also specifies signup/login with hashed bearer tokens,
  persistent tables for users/catalog/carts/orders, an order-status simulator,
  a browser UI, and eight MCP tools.

These are not all implemented yet. This change adds the initial model-backed
chat endpoint only; it does not search the food data, use MCP tools, manage
users/carts/orders, or place orders.

## Run the initial FastAPI model endpoint

Use Python 3.10+ (or another version supported by the pinned dependencies):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set LLM_PROVIDER to gemini or groq and provide that provider's API key.
uvicorn app.main:app --reload
```

The configured provider is the one the agent will use; set `LLM_PROVIDER`
to `gemini` or `groq`. Keep API keys in `.env`, never in source control.

Try the request:

```bash
curl -X POST http://127.0.0.1:8000/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"query":"Suggest a vegetarian dinner"}'
```

`GET /health` checks that the API is running. FastAPI's interactive API
documentation is available at `http://127.0.0.1:8000/docs`.

## File responsibilities

- `app/main.py`: creates the FastAPI app and manages model-client lifecycle.
- `app/config.py`: reads model selection, model names, and API keys from the
  environment.
- `app/schemas.py`: validates chat input and response shape.
- `app/api.py`: exposes `POST /api/chat`.
- `app/agent/llm.py`: sends the query to the configured Groq or Gemini SDK.
- `.env.example`: lists the supported model settings without credentials.
- `tests/test_api.py`: tests the endpoint response shape and input limit.

Next, implement the shared business services and database, then the MCP tools
and tool-calling agent loop described in `ARCHITECTURE.md`.

## FastAPI learning links

- [Official FastAPI GitHub repository](https://github.com/fastapi/fastapi)
- [Official FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/)
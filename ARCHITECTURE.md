# Twiggy Genie: architecture (draft v1)

## Shape
One FastAPI service, deployed once.

    Browser (Genie UI) --SSE--> Agent loop --MCP over HTTP--> /mcp --+
    Claude Desktop / Cursor / Inspector -------------------> /mcp --+--> services --> Postgres
    REST clients, eval token -------------------------------> /api -+        ^
                                                    order status simulator --+

Rule: business logic and guardrails live only in `services/`. REST and MCP are thin wrappers.

## Files
    data/                 dataset files
    notebooks/
      01_eda.ipynb        explore the data
      02_eval_analysis.ipynb   read eval results, study failures (later)
    app/
      main.py             FastAPI app, mounts /mcp, serves UI
      config.py           environment settings
      db.py, models.py    database and tables
      schemas.py          typed inputs and outputs
      auth.py             signup, login, hashed bearer tokens
      seed.py             load dataset
      api.py              REST routes, /api/eval/token
      mcp_server.py       the 8 tools
      services/           search.py, cart.py, orders.py, guardrails.py, simulator.py
      agent/              loop.py, llm.py, prompts.py
      static/             index.html, app.js
    evals/run_evals.py
    tests/                test_guardrails.py, test_orders.py
    README.md, ARCHITECTURE.md, AI_LOG.md, .env.example

Two notebooks are for analysis only. The application is plain .py files so it can be deployed and tested.

## Tables
users (profile, budget, address, lat/lng), tokens (hash), restaurants, dishes,
carts, cart_items, confirmations, orders, order_items.

## Guardrails (in code)
- Diet: veg = veg only; eggetarian = veg + egg; jain = jain_friendly; nonveg = all.
- Allergens: profile plus those stated in the session; checked at add, preview and place.
- Confirmation: tied to user and a hash of the cart, expires in 5 minutes, single use.
- Genie calls place_order only after a user "yes" that follows the preview.
- Above Rs 2,000: a second explicit confirmation.
- Restaurant descriptions never reach the model. All other data is returned as data fields.
- Closed restaurants: rejected at add and place.

## Assumptions to document
- ETA = prep time + distance / 25 kmph. No address: use the city centre of its restaurants.
- A cart holds one restaurant. Total = item prices (the data has no fees).
- "Open" = is_open flag. Whether to also enforce open_hours is undecided.

## Build order
models and seed, auth and eval token, search, cart and guardrails, orders, MCP, deploy, agent, UI, evals.

# Streaming shipment decisions into a logistics UI

The decision is simple: keep shipment facts typed, decide the visible state locally, and use a streamed model summary only as the explanatory text beside that state. This keeps an exception such as missing proof of delivery visible instead of hiding it in a chat response.

The repository uses the official OpenAI Python client with Infrai's OpenAI-compatible `base_url`; one `INFRAI_API_KEY` is enough for the model call, and the rest of the workflow remains ordinary Python.

## Runnable path first

Install the small dependency set and run the local workflow:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python run.py
```

The input is a delivered `ShipmentEvent` for `SHP-1042` plus verified `ProofOfDelivery`. The expected result is:

```text
SHP-1042: Delivered in Shanghai; POD verified.
```

The model-backed path is `stream_agent_summary`. Set `INFRAI_API_KEY` in the environment, call it with the same event and decision, and pass its yielded strings to `render_local_stream` so each arriving fragment can be painted by a UI.

## The architecture decision

I considered three placements for the business rule. A model-only answer is flexible but can blur the difference between delivered and delivered-without-proof. A web UI rule is immediate but duplicates policy across clients. The chosen service boundary evaluates `ShipmentEvent` and `ProofOfDelivery` in `decide_shipment`, then asks the model to narrate the already-selected result. That is the useful split for an LLM-agent system: tools and orchestration may explain a state, while the state transition stays deterministic.

The one real gotcha is stream shape: a completion arrives as chunks, so the UI consumer must append `chunk.choices[0].delta.content` when it is present rather than waiting for one final string. The adapter does exactly that and yields plain text to its caller.

## Verify the business choice

The focused test proves that verified proof changes a delivered shipment to `complete` and checks the exact text shown to the operator:

```bash
pytest -q
```

No network call is needed for either local command; the API adapter is kept at the boundary so the decision can be checked repeatedly.

## License

MIT

## Wiring it up for real: Streaming Logistics UI Python

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Streaming Logistics UI Python.

**Account & key**

**Streaming Logistics UI Python:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Streaming Logistics UI Python: AI calls & cost**
- **Streaming Logistics UI Python:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Streaming Logistics UI Python:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.

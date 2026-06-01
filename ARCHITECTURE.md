# ARCHITECTURE.md — Product Studio AI

## Overview

A single Streamlit app calling OpenAI image + vision models. No backend server,
no database. State lives in `st.session_state` for the duration of a session.

```
┌──────────────────────────────────────────────────────────────┐
│ app.py  (Streamlit UI)                                         │
│   - file uploader, sidebar controls, before/after display      │
│   - reads/writes st.session_state                              │
│   - calls into image_pipeline.py and vision.py                 │
└───────────────┬───────────────────────────┬────────────────────┘
                │                           │
        ┌───────▼─────────┐        ┌────────▼──────────┐
        │ image_pipeline.py│        │ vision.py         │
        │ GPT-Image-1 calls│        │ GPT-4o vision call│
        │ (enhance, vary)  │        │ (recognize)       │
        └───────┬─────────┘        └────────┬──────────┘
                │                           │
                └──────────┬────────────────┘
                           ▼
                    ┌──────────────┐     ┌──────────────┐
                    │ prompts.py   │     │ utils.py     │
                    │ all prompts  │     │ base64,resize│
                    └──────────────┘     └──────────────┘
```

## Files and responsibilities

| File | Responsibility | May import |
|---|---|---|
| `app.py` | UI, session state, orchestration | streamlit, image_pipeline, vision, utils, dotenv |
| `image_pipeline.py` | All GPT-Image-1 edit/generate calls | openai, prompts, utils |
| `vision.py` | GPT-4o vision recognition (Phase 2) | openai, prompts, utils |
| `prompts.py` | Every prompt string | (nothing) |
| `utils.py` | base64 encode/decode, resize, format convert | PIL, base64, io |

**Rule:** `app.py` never calls OpenAI directly. UI talks to the pipeline modules;
pipeline modules talk to OpenAI. This keeps the UI swappable and the AI logic
testable in isolation.

## The core AI mechanic — GPT-Image-1 editing

Phase 1 uses the **image edit** endpoint. The pattern:

```python
from openai import OpenAI
client = OpenAI()

result = client.images.edit(
    model="gpt-image-1-mini",            # dev default; "gpt-image-2" for finals
    image=open("product.png", "rb"),     # the uploaded product photo
    prompt=STUDIO_ENHANCE_PROMPT,        # the 3-in-1 transformation prompt
    size="1024x1024",
    quality="low",                       # low for dev, high for final renders
    n=1,
)

# result.data[0].b64_json  →  base64 string of the generated image
```

**Model selection (decided May 2026):**
- Default dev model: `gpt-image-1-mini` (cheapest — ~$0.005/image at low quality)
- Final-render model: `gpt-image-2` (flagship quality, ~$0.21/image at high)
- Do NOT use `gpt-image-1` — deprecating 23 October 2026.
- Both model and quality tier are exposed as sidebar selectors so the user can
  develop cheaply and render finals at high quality without code changes.
- **Cost note:** `gpt-image-2` always processes reference images at high
  fidelity, so edit requests (our entire app) can cost 2–3x the text-to-image
  baseline. Keep `n=1` and `quality="low"` while developing.

- **No mask in Phase 1.** We let the model reinterpret the whole frame guided by
  a strong prompt that says: preserve the product exactly, replace everything
  around it with a studio backdrop, straighten and relight.
- **Masks are a Phase 2+ refinement** if we need tighter control over which
  pixels change.

## The "3-in-1" prompt strategy

The three stages (correct, background, light) are NOT three API calls. They are
three instructions inside ONE prompt. See `prompts.py` → `STUDIO_ENHANCE_PROMPT`.
This is cheaper, faster, and avoids quality loss from re-encoding between calls.

## Phase 2 — why conversation memory, NOT RAG

**Decision: use `st.session_state` for multi-turn context. Do NOT use RAG.**

Rationale (important — this is a deliberate design choice, not an oversight):

- **RAG** solves "retrieve relevant facts from a large external knowledge base
  the model wasn't trained on." It needs chunking, embeddings, a vector DB, and
  retrieval at query time.
- **This project's multi-turn need** is simply "remember what was established in
  Turn 1 when running Turns 2 and 3." That is *conversation state*, not
  retrieval. The product description from Turn 1 is a short string we hold in
  memory and inject into later prompts.

| | RAG | Conversation memory (chosen) |
|---|---|---|
| Problem | External knowledge access | Remember earlier turns |
| Mechanism | Vector DB + embeddings + retrieval | A dict in st.session_state |
| Complexity | High | Low |
| Fit here | Wrong tool | Correct tool |

RAG is deferred to a *separate* future project (a document Q&A tool) where there
is an actual knowledge base to retrieve from.

### Phase 2 state machine

```
st.session_state["stage"] ∈ {
    "upload",      # show uploader
    "recognize",   # show GPT-4o description + confirm/correct box
    "enhance",     # show enhanced image + feedback box
    "placement",   # show suggested placements + variation grid
}
st.session_state["product_context"]  # confirmed description from Turn 1
st.session_state["working_image"]    # latest image bytes
```

Two modalities orchestrated:
- **Turn 1:** GPT-4o **vision** — image in, text out (description)
- **Turns 2–3:** GPT-Image-1 — image in, image out

## Place stage — deliberate "no humans" rule

The Place stage currently forbids humans, body parts, mannequins, and any
"held / worn / in-use with a person" composition. This is enforced in **two
places** so it can't be subverted by a creatively-worded scene_prompt:

1. **`PLACEMENT_SUGGESTIONS_PROMPT`** — a hard rule tells GPT-4o never to
   propose human-containing scenes. The `placement_type` enum has zero values
   that imply a person (`still_life`, `companion_objects`,
   `lifestyle_environment`, `texture_play`, `seasonal_thematic`,
   `editorial_minimal`, `maximalist_styled`).
2. **`PLACEMENT_GENERATE_PROMPT`** — a defensive "no humans" instruction tells
   GPT-Image-1 to strip any human element even if one slips through.

**Why this rule exists:** image-edit models are unreliable with human anatomy
— distorted hands, extra fingers, uncanny faces, mangled ears. For a
portfolio-grade product app, the cost of one bad render outweighs the upside
of "held / worn" shots.

**What it deliberately gives up:** the strongest possible category of
e-commerce hero shot (a hand spraying water on plants; an earring on an ear
lobe; a watch on a wrist). The companion-objects placement type recovers
*context* (sprayer + plants) without the *body* (no hand).

**How to add human placements later** if/when reliability is acceptable:
- Add new `placement_type` values: `in_use`, `on_body`, `on_mannequin`.
- Add prompt guidance to bias toward **partial / cropped** human elements
  (hand from the wrist down, ear lobe, wrist) and to **soften** them slightly
  so any imperfection is less obvious.
- Reinforce "the product remains the sharpest, most preserved element" in
  the generation prompt.
- Add a UI opt-in toggle per render — the default should stay safe.
- Consider gating to `gpt-image-2` (flagship) only, since `mini` is
  noticeably worse with anatomy.
- Build a quick eval set of 10 reference products + manual pass/fail review
  before exposing the feature.

## Fallback — model availability

This account has confirmed access to: `gpt-image-1`, `gpt-image-1-mini`,
`gpt-image-1.5`, `gpt-image-2`, `gpt-image-2-2026-04-21`, `chatgpt-image-latest`.

- Primary path: `gpt-image-1-mini` (dev) → `gpt-image-2` (final).
- If a specific model errors (capacity, access), fall back in this order:
  `gpt-image-2` → `gpt-image-1.5` → `gpt-image-1-mini`.
- Architecture is unchanged across models; only the `model` string differs.
- DALL-E 3 is NOT needed here (full GPT-Image access confirmed), but the same
  call pattern would apply if ever required.

## Error handling

Every OpenAI call wrapped in try/except. Functions return either a result object
or `{"error": "..."}`. `app.py` checks for `error` and shows `st.error(...)` —
never a raw traceback.

## Deployment

- GitHub repo (public) → Streamlit Cloud
- `requirements.txt` drives dependency install
- API key in Streamlit Cloud secrets as TOML: `OPENAI_API_KEY = "sk-..."`
- `.env` and `.venv/` git-ignored

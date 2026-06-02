# 📸 Product Studio AI

Turn a crooked phone snapshot into a clean, studio-quality e-commerce listing
image in one click — powered entirely by OpenAI's GPT-Image models.

> Built as an AI-first portfolio project. No OpenCV, no rembg, no classical
> computer-vision libraries. The perspective correction, background removal,
> and lighting are all handled by a single prompt to GPT-Image-1.

---

## What it does

Upload an amateur product photo and the app returns a studio-styled listing
image with:

- ✅ **Straightened perspective** — no more tilted or skewed shots
- ✅ **Clean white studio backdrop** — original background removed entirely
- ✅ **Professional soft lighting** with a natural drop shadow
- ✅ **Preserved product identity** — shape, colour, labels, and logos
  reproduced faithfully from the input

All three transformations happen in **one API call** using a single
carefully-engineered prompt — cheaper and faster than chaining multiple calls.

---

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| UI | Streamlit | Fastest path from Python script to deployed web app |
| Image model | `gpt-image-1-mini` (dev) / `gpt-image-2` (final) | Configurable from the sidebar — develop cheap, render polished |
| Image I/O | Pillow (PIL) | For resize + base64 only; never for the actual enhancement |
| Secrets | python-dotenv (local) / Streamlit secrets (cloud) | Same code, two environments |
| Deps manager | `uv` | Single command boots the whole app |

---

## Project structure

```
product-studio-ai/
├── app.py              # Streamlit UI — no OpenAI calls here
├── image_pipeline.py   # All GPT-Image-1 API calls
├── prompts.py          # Every prompt string lives here
├── utils.py            # base64 + resize helpers
├── requirements.txt
├── .env.example
└── README.md
```

**Separation of concerns rule:** `app.py` never imports `openai` directly. The
UI talks to `image_pipeline.py`, which is the only module that knows how to
call OpenAI. This makes the UI swappable and the AI logic testable in isolation.

See [`ARCHITECTURE.md`](./ARCHITECTURE.md) for the full design and the
deliberate choice of session state over RAG for Phase 2 multi-turn flows.

---

## Run it locally

### Requirements
- Python 3.12+
- An OpenAI API key with access to GPT-Image models
- [`uv`](https://docs.astral.sh/uv/) (or use plain `pip` if you prefer)

### Setup
```bash
git clone <this-repo>
cd product-studio-ai
cp .env.example .env          # then paste your OPENAI_API_KEY into .env
```

### Launch
```bash
uv run --with streamlit --with python-dotenv --with Pillow --with openai \
  streamlit run app.py
```

Or with pip:
```bash
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501.

---

## Sidebar controls

| Control | Default | Notes |
|---|---|---|
| Model | `gpt-image-1-mini` | Switch to `gpt-image-2` for portfolio-quality renders |
| Quality | `low` | Keep low while iterating on prompts |
| Output size | `1024x1024` | Square is the e-commerce standard |
| Variations | `1` | Each variation costs the same as one full call |

### Cost notes
- `gpt-image-1-mini` + `low` quality ≈ **$0.005/image**
- `gpt-image-2` + `high` quality ≈ **$0.21/image** (always processes reference
  image at high fidelity, so edits cost 2–3× text-to-image)
- The app shows a cost warning when you bump variations above 1

---

## Deploy to Streamlit Cloud

1. Push this repo to a **public** GitHub repository
2. Sign in at [share.streamlit.io](https://share.streamlit.io) and click
   **New app**
3. Point it at your repo and `app.py`
4. Under **Advanced → Secrets**, paste:
   ```toml
   OPENAI_API_KEY = "sk-..."
   ```
5. Deploy — your app goes live at `<your-app>.streamlit.app`

The same code that runs locally with `.env` also runs on Streamlit Cloud with
secrets — no code changes needed.

---

## Roadmap

### ✅ Phase 1 — One-shot enhancer (this version)
Upload → single AI call → before/after → download.

### 🛠️ Future enhancements
- **True cross-refresh persistence.** Stage is mirrored to the URL today
  (`?stage=...`), but image bytes and AI results are wiped on a hard browser
  refresh. Options for full persistence: browser `localStorage` via
  `streamlit-js-eval`, or server-side storage keyed by a session UUID.
- **Model / mannequin / in-use placements (deliberately deferred).** The Place
  stage currently enforces a hard "no humans, no body parts, no mannequins"
  rule in both `PLACEMENT_SUGGESTIONS_PROMPT` and `PLACEMENT_GENERATE_PROMPT`.
  This avoids the reliability cliff of image-edit models with human anatomy
  (distorted hands, uncanny faces) while keeping outputs portfolio-grade.
  A future "on-body / in-use" pass would need: (a) a new `placement_type`
  enum value (`in_use`, `on_body`, `on_mannequin`), (b) prompt guidance to
  bias toward partial / cropped human elements (a hand from the wrist down,
  an ear lobe, a wrist) and to soften them slightly so imperfections are
  less obvious, (c) an explicit "product remains sharp / most preserved
  element" reinforcement, and (d) a UI affordance for the user to opt in
  per render (so the default stays safe). Likely also worth gating to the
  flagship `gpt-image-2` model, which handles humans better than `mini`.

### 🔜 Phase 2 — Conversational multi-turn flow
- **Turn 1 — Recognize:** GPT-4o Vision describes the product (type, material,
  colour, features); user confirms or corrects
- **Turn 2 — Enhance:** the enhancer, now informed by confirmed product context
  for higher fidelity
- **Turn 3 — Placement:** AI suggests 3–4 placement / styling concepts based on
  the product type; user picks; multiple variations generated

Context carried across turns via `st.session_state` (not RAG — see
[`ARCHITECTURE.md`](./ARCHITECTURE.md) for why).

---

## Credits

Built with:
- [OpenAI GPT-Image-1](https://platform.openai.com/docs/guides/images) for image transformation
- [Streamlit](https://streamlit.io) for the UI
- [Pillow](https://python-pillow.org/) for image I/O

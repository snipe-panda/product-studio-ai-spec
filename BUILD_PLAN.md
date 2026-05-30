# BUILD_PLAN.md — Step-by-Step Sequence

> Claude Code: follow this in order. Stop after each step, tell the user how to
> test, and wait for confirmation before the next step. Do not skip ahead.

## PHASE 1 — One-shot enhancer (MVP)

### Step 1 — Project scaffold + upload UI
- Create folder structure and empty module files (`app.py`, `image_pipeline.py`,
  `prompts.py`, `utils.py`). Do NOT create `vision.py` yet (that is Phase 2).
- Set up `.env` loading, `.gitignore`, `requirements.txt`.
- Build the Streamlit shell: title, sidebar (image size selector, **model
  selector defaulting to `gpt-image-1-mini`, quality selector defaulting to
  low**), a file uploader that accepts JPG/PNG, and display of the uploaded image.
- **Concept to explain:** Streamlit file uploader returns an in-memory file
  object; how images are held in memory vs on disk.
- **Test:** upload an image, see it render. No AI yet.

### Step 2 — Image utilities (base64 + resize)
- In `utils.py`: functions to (a) resize an uploaded image down to a max
  dimension to control cost, (b) convert a PIL image / uploaded file to the
  bytes format the OpenAI SDK expects, (c) decode a returned base64 string back
  into a displayable image.
- **Concept to explain:** base64 encoding — why the API needs images as
  text-encoded bytes, and the encode/decode round trip.
- **Test:** write a tiny scratch check (or Streamlit debug expander) that shows
  the resized image dimensions and confirms a base64 round-trip works.

### Step 3 — The enhancement prompt
- In `prompts.py`: author `STUDIO_ENHANCE_PROMPT` — the single 3-in-1 prompt
  covering perspective correction, studio background replacement, and lighting.
  Must include strong preservation constraints (do not alter product colour,
  shape, labels, text, or invent features).
- **Concept to explain:** prompt engineering for image editing — how
  instructions map to pixels, why preservation constraints matter.
- **Test:** none yet (prompt is data); review the prompt wording with the user.

### Step 4 — Wire the GPT-Image-1 call
- In `image_pipeline.py`: `enhance_image(image_bytes, model, size, quality, n=1)`
  calling `client.images.edit(...)`. Wrap in try/except, return result or
  `{"error": ...}`. Pass model + quality from the sidebar (default
  `gpt-image-1-mini`, low quality).
- In `app.py`: add an "Enhance" button that calls this, shows a spinner, stores
  result in `st.session_state`.
- **Concept to explain:** the images.edit endpoint, the `n` parameter, the
  shape of the response (`data[0].b64_json`).
- **Test:** upload → enhance → see a generated studio image.

### Step 5 — Before/after UI + download
- Two-column before/after display.
- Download button for the enhanced image (decode base64 → bytes → download).
- Sidebar: variation count selector (1–4) wired to `n`; show a cost note.
- Graceful error display.
- **Concept to explain:** st.columns layout, st.download_button with binary data.
- **Test:** full flow, try n=1 and n=4, try an error case (e.g. tiny/blank image).

### Step 6 — Polish + deploy
- `README.md` (problem, stack, architecture, run instructions, screenshots,
  roadmap noting Phase 2).
- `requirements.txt` finalized (`pip freeze` or hand-curated minimal set).
- Push to GitHub (public), deploy to Streamlit Cloud, set secrets.
- **Test:** all flows work on the live `.streamlit.app` URL.

**>>> STOP. Phase 1 is the deliverable. Do not start Phase 2 until the user
confirms Phase 1 is deployed and they want to continue. <<<**

---

## PHASE 2 — Multi-turn conversational flow (only after Phase 1 ships)

### Step 7 — Add vision recognition (Turn 1)
- Create `vision.py`: `recognize_product(image_bytes)` using GPT-4o vision,
  returns a structured description (type, material, colour, key features).
- **Concept:** vision API — image in, text out; different from image generation.
- **Test:** upload → see AI description.

### Step 8 — Recognition feedback + session state
- Show the description; let the user confirm or correct it.
- Introduce `st.session_state["stage"]` state machine and
  `st.session_state["product_context"]`.
- **Concept:** conversation memory vs RAG (see ARCHITECTURE.md); state machines
  in Streamlit.
- **Test:** correct the description, confirm it persists across reruns.

### Step 9 — Context-informed enhancement (Turn 2)
- Feed the confirmed product context into the enhancement prompt for higher
  fidelity. Add a feedback box ("make background warmer") that re-runs.
- **Test:** enhancement reflects the confirmed context and feedback.

### Step 10 — Placement suggestions + variations (Turn 3)
- Based on `product_context`, AI suggests 3–4 placement styles. User picks one;
  generate multiple variations (`n`) of that placement.
- Display as a selectable grid; download any.
- **Test:** suggestions are relevant to the product type; variation grid works.

### Step 11 — Final polish + redeploy
- Update README with Phase 2; redeploy; verify live.

---

## Guardrails recap (from CLAUDE.md)
- AI-first only — no OpenCV/rembg for transformations.
- Plan before coding each step; one step at a time; explain new concepts.
- Run and verify before declaring a step done.
- Never commit `.env`; never hardcode the key.

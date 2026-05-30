# CLAUDE.md — Project Operating Guide

> This file is read automatically by Claude Code on startup. It defines how you
> (Claude Code) should behave while building this project. Read it fully before
> writing any code.

## Project: Product Studio AI

An **AI-first** Streamlit web app that turns a crooked, amateur product photo into
a clean, studio-quality e-commerce listing image. The transformation is done
**entirely through OpenAI image models (GPT-Image-1)** — NOT through traditional
computer-vision libraries.

## Hard constraints (do not violate)

1. **AI-first only.** Do NOT use OpenCV, rembg, scikit-image, or any classical
   CV library for the image transformation logic. Perspective correction,
   background removal, and lighting must all be done via GPT-Image-1 prompts.
   PIL/Pillow is permitted ONLY for file I/O, resizing, and format conversion —
   never for the actual enhancement.
2. **Stack is fixed:** Python 3.12+, Streamlit, OpenAI Python SDK. No FastAPI,
   no React, no Flask. Keep it a single Streamlit app.
   **Image model:** Make the model configurable via a sidebar selector. Default
   to `gpt-image-1-mini` during development (cheapest), and offer `gpt-image-2`
   (current flagship, best quality) for final renders. Do NOT use `gpt-image-1`
   — it deprecates on 23 October 2026. Also offer a quality tier selector
   (low / medium / high); default to low while developing to control cost.
3. **Separation of concerns** (mirror this structure exactly):
   - `app.py` — Streamlit UI only. No direct OpenAI calls.
   - `image_pipeline.py` — all GPT-Image-1 calls.
   - `vision.py` — the GPT-4o vision call (used in Phase 2, not Phase 1).
   - `prompts.py` — every prompt string. No prompt text inline in other files.
   - `utils.py` — base64, resize, format helpers.
4. **Secrets:** API key loaded from `.env` via python-dotenv locally, and from
   Streamlit secrets when deployed. NEVER hardcode the key. NEVER commit `.env`.
5. **Cost awareness:** Default image size during development is `1024x1024` but
   provide a sidebar toggle. Default number of variations is 1. Warn the user in
   the UI about per-image cost.

## Build in phases — do not skip ahead

This project is built in TWO phases. **Build and fully test Phase 1 before
touching Phase 2.** Do not scaffold Phase 2 files until Phase 1 works end to end.

- **Phase 1 — One-shot enhancer (MVP).** Upload → single GPT-Image-1 edit call
  that does all three transformations in one prompt → display before/after →
  download. This is the whole deliverable for Phase 1.
- **Phase 2 — Multi-turn conversational flow.** Adds product recognition
  (GPT-4o vision), human feedback loops, context memory via `st.session_state`,
  and placement variations. Only begin after Phase 1 is deployed.

See `BUILD_PLAN.md` for the step-by-step sequence and `ARCHITECTURE.md` for the
technical design.

## Working style I expect from you

- **Plan before coding.** At the start of each step, state what you will change
  and which files, then wait for my confirmation before writing code.
- **One step at a time.** After each step, stop. Tell me how to run and test it.
  Do not chain multiple steps without me testing in between.
- **Explain the new concept.** Each step introduces a concept (base64, vision
  API, inpainting, session state). Briefly explain it when it first appears — I
  am learning, not just shipping.
- **Run and verify.** Before telling me a step is done, run the app yourself
  (or the relevant script) and confirm it works. Report what you tested.
- **Ask, don't assume.** If a requirement is ambiguous, ask one clear question
  rather than guessing.
- **Keep it simple.** Prefer the smallest change that works. No premature
  abstraction, no extra dependencies without asking.

## Definition of done (Phase 1)

- [ ] App runs locally with `streamlit run app.py`
- [ ] User can upload a JPG/PNG product photo
- [ ] One GPT-Image-1 call returns a studio-styled image
- [ ] Before/after shown side by side
- [ ] Download button for the result
- [ ] Sidebar: image size + (later) variation count
- [ ] Graceful error handling — no raw tracebacks shown to the user
- [ ] `.env` not committed; `requirements.txt` present; `README.md` written

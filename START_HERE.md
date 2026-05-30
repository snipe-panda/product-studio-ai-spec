# START HERE — How to use this package with Claude Code

This folder is a **build spec** for Claude Code. You drop it into a project
folder, launch Claude Code, and Claude reads these files to build the app with
you — step by step, with guardrails already set.

## What's in this package

| File | Purpose | Who reads it |
|---|---|---|
| `CLAUDE.md` | Operating guide + hard constraints. Auto-read by Claude Code on startup. | Claude Code |
| `PRD.md` | Product requirements — what & why | Claude Code + you |
| `ARCHITECTURE.md` | Technical design, file responsibilities, RAG-vs-memory rationale | Claude Code + you |
| `BUILD_PLAN.md` | Ordered, step-by-step build sequence | Claude Code |
| `prompts.py` | Starter prompts (already written) | becomes project code |
| `.env.example` | Template for your API key | you |
| `.gitignore` | Pre-configured | project |
| `requirements.txt` | Dependencies | project |

## Setup (one time, ~10 min)

### 1. Install Claude Code (if not already)
```bash
npm install -g @anthropic-ai/claude-code
claude --version
```
(Needs Node.js. If `node --version` fails, install via `brew install node`.)

### 2. Create the project folder and drop this package in
```bash
mkdir -p ~/Documents/product-studio-ai
cd ~/Documents/product-studio-ai
# Copy all files from this package into here, including the dotfiles:
#   CLAUDE.md, PRD.md, ARCHITECTURE.md, BUILD_PLAN.md, prompts.py,
#   .env.example, .gitignore, requirements.txt
```

### 3. Create your real .env
```bash
cp .env.example .env
# then edit .env and paste your real OPENAI_API_KEY
```

### 4. Launch Claude Code in the folder
```bash
cd ~/Documents/product-studio-ai
claude
```

## The first message to send Claude Code

Paste this exactly as your opening prompt:

```
Read CLAUDE.md, PRD.md, ARCHITECTURE.md, and BUILD_PLAN.md in this folder before
doing anything. Then confirm you understand the project in a short summary:
the goal, the hard constraints, and the two-phase plan.

Do NOT write any code yet. After your summary, propose your plan for Step 1 only
(from BUILD_PLAN.md) and wait for my approval.
```

## How to work with it after that

- Claude proposes a plan for each step → you approve → it writes code → you test.
- After each step, **actually run and test** before moving on.
- Ask "why" whenever it introduces something new — the spec tells it to explain,
  but you reinforcing that habit is how you learn.
- If Claude tries to jump ahead or use OpenCV/rembg, point it back to CLAUDE.md.

## Guardrails already baked in (so you don't have to police them)

- AI-first only — no OpenCV/rembg for transformations
- Fixed stack: Python + Streamlit + OpenAI
- Strict file separation (UI / pipeline / prompts / utils)
- Phase 1 must ship before Phase 2 starts
- Plan-before-code, one-step-at-a-time, explain-the-concept
- Never commit `.env`

## Model choice (confirmed access)

Your account has access to the full GPT-Image lineup. The spec defaults to
`gpt-image-1-mini` for cheap development and offers `gpt-image-2` (flagship) for
final renders, both selectable in the sidebar. It deliberately avoids
`gpt-image-1` (deprecating 23 Oct 2026). If you want to start on the flagship
immediately, just pick `gpt-image-2` in the sidebar — no code change needed.

## Your role vs Claude's role

| You decide | Claude executes |
|---|---|
| Product direction, scope changes | Code, file structure |
| Approve/reject each step's plan | Implementation details |
| Test and give feedback | Running, debugging, explaining |
| Prompt wording preferences | Wiring prompts into the app |

You stay the product owner. Claude is the engineer. That's the right division for
a portfolio project where you need to explain every decision in interviews.
```

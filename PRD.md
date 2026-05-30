# PRD — Product Studio AI

**Version:** 1.0
**Owner:** Apoorv
**Status:** Ready for build

---

## 1. Problem

Small sellers, D2C founders, and marketplace vendors photograph products on
phones in poor conditions — crooked angles, messy backgrounds, bad lighting.
Professional product photography is expensive and slow. The result is
low-converting listings.

## 2. Solution

A web app where a user uploads one raw product photo and receives a
studio-quality listing image — straightened, on a clean studio backdrop, with
professional lighting and a soft shadow — generated entirely by AI image models.

## 3. Target user

- D2C / marketplace sellers (Amazon, Etsy, Shopify, Instagram shops)
- Non-technical. Wants one upload, one good image out.
- Cost-sensitive — values "good enough, instant, cheap" over "perfect, slow,
  expensive."

## 4. Scope

### Phase 1 — One-shot enhancer (MVP)
- Upload a single product image (JPG/PNG, max ~10 MB)
- One AI call performs all three transformations in a single prompt:
  1. **Perspective correction** — straighten the product, front-on or
     three-quarter as appropriate
  2. **Background** — remove the original, replace with a clean seamless
     studio backdrop (white or light grey)
  3. **Lighting & finish** — soft, even studio lighting with a natural soft
     shadow beneath the product
- Show before/after side by side
- Download the result
- Sidebar controls: output size, (optional) number of variations

### Phase 2 — Multi-turn conversational flow
- **Turn 1 — Recognize:** GPT-4o vision describes the product; user confirms or
  corrects (e.g. "it's a cardholder, not a wallet; vegan leather")
- **Turn 2 — Enhance:** the one-shot enhancer, now informed by the confirmed
  product context for better fidelity
- **Turn 3 — Placement:** AI suggests placement styles based on the product
  type from Turn 1 (e.g. "marble surface," "in-hand lifestyle," "minimalist
  desk"); user picks; AI generates multiple variations of the chosen placement
- Context carried across turns via `st.session_state` (NOT RAG — see
  ARCHITECTURE.md for the rationale)

### Explicitly OUT of scope (for now)
- User accounts / auth
- Saving history to a database
- Batch upload of multiple products
- Payment / billing
- Video

## 5. Success metrics

- A user can go from upload to downloaded studio image in under 60 seconds
  (Phase 1)
- The enhanced image preserves the product's true shape, colour, and key
  features (no hallucinated details, logos, or distortions)
- Cost per enhanced image stays under ~$0.20

## 6. Key risks

| Risk | Mitigation |
|---|---|
| Model alters the product (wrong colour, invented features, logo distortion) | Strong prompt constraints: "preserve exact product, do not invent or alter features, labels, or text." Show before/after so the user can reject. |
| Cost runs away during testing | Sidebar size toggle; default n=1; OpenAI budget cap; warn in UI |
| GPT-Image-1 access not enabled | DALL-E 3 fallback path documented in ARCHITECTURE.md |
| Large uploads slow / fail | Resize client-side before sending; cap input dimensions |

## 7. Non-functional requirements

- **Performance:** single enhancement returns within ~30 seconds
- **Usability:** one-screen flow, no manual required
- **Security:** API key never exposed client-side or committed
- **Portability:** runs locally and on Streamlit Cloud with no code change

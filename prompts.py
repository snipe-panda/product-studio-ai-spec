"""
prompts.py — All prompt strings for Product Studio AI.

Keep every prompt here. No prompt text inline in app.py, image_pipeline.py,
or vision.py. This makes prompt iteration (the highest-churn part of an AI app)
safe and isolated from application logic.
"""

# ══════════════════════════════════════════════════════════════════════════════
# PHASE 1 — One-shot studio enhancement (3-in-1)
# ══════════════════════════════════════════════════════════════════════════════
# This single prompt instructs GPT-Image-1 to perform all three transformations
# at once: perspective correction, background replacement, lighting + shadow.
# Preservation constraints are critical — the model must not alter the product
# itself, only its orientation, background, and lighting.

STUDIO_ENHANCE_PROMPT = """
You are a professional product photographer and retoucher. You will receive one
amateur product photograph. Your job is to transform it into a clean,
studio-quality e-commerce listing image.

═══════════════════════════════════════════════════════
STEP 0 — ANALYSE THE INPUT FIRST
═══════════════════════════════════════════════════════
Before making any changes, carefully study the product in the photo:
- Identify the exact shape, size, and proportions of the product
- Note every colour, material, texture, and finish on its surface
- Read and memorise every label, logo, text, pattern, and marking
- Note the product's current orientation and any tilt or skew

You will use this analysis as your reference. The product you output must
be a faithful reproduction of this exact product — not a generic version of it.

═══════════════════════════════════════════════════════
STEP 1 — PERSPECTIVE & ORIENTATION
═══════════════════════════════════════════════════════
- Straighten the product so it sits perfectly upright with no tilt or skew
- Present it from a clean front-facing or slight three-quarter angle
  (whichever shows the most important face of the product)
- The product should appear as if photographed from eye-level or slightly above,
  with a natural, undistorted perspective — no extreme angles, no fisheye
- If the product has a natural "display side" (e.g. a label, a screen, a logo),
  ensure that face is visible and forward-facing

═══════════════════════════════════════════════════════
STEP 2 — BACKGROUND
═══════════════════════════════════════════════════════
- Remove the original background completely — no remnants, no halos, no fringing
- Replace with a pure seamless studio backdrop:
  · Colour: bright white (#FFFFFF) or very light neutral grey (#F2F2F2)
  · Texture: perfectly smooth, no gradients, no vignette, no props, no surfaces
- The background must be completely flat and uniform — identical to what you
  would see in a high-end Amazon or Apple product listing

═══════════════════════════════════════════════════════
STEP 3 — LIGHTING & SHADOW
═══════════════════════════════════════════════════════
Lighting:
- Apply soft, diffused, even studio lighting from a slight front-top angle
- The light should wrap around the product with no harsh shadows on its surface
- Highlights should be gentle and specular — bright enough to show material
  finish (matte, glossy, metallic) without blowing out
- No coloured light, no dramatic side-lighting, no dark shadows on the product

Shadow:
- Add one single, soft, natural drop shadow directly beneath the product
- The shadow should be short (not long or dramatic), soft-edged, and low opacity
  (~20–30% opacity) — just enough to "ground" the product on the surface
- The shadow falls straight down, not at an angle

═══════════════════════════════════════════════════════
STEP 4 — OUTPUT COMPOSITION
═══════════════════════════════════════════════════════
- The product should be centred horizontally and vertically in the frame
- The product should occupy approximately 75–80% of the frame height
- Leave equal, balanced white space on all four sides
- Do not crop any part of the product
- Output a single square image

═══════════════════════════════════════════════════════
CRITICAL — WHAT MUST NOT CHANGE
═══════════════════════════════════════════════════════
The following must be reproduced exactly as they appear in the input photo:
✗ Do NOT change the product's shape, silhouette, or proportions
✗ Do NOT change any colours — match them exactly to the input
✗ Do NOT alter, blur, distort, or remove any text, labels, or logos
✗ Do NOT add features, parts, or details that are not in the input photo
✗ Do NOT remove features, parts, or details visible in the input photo
✗ Do NOT change the material or texture of any surface
✗ Do NOT make the product look like a "generic" version of its category

Only three things may change: orientation, background, and lighting.
""".strip()


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 2 — Recognition (Turn 1) — used by vision.py
# ══════════════════════════════════════════════════════════════════════════════

RECOGNIZE_PRODUCT_PROMPT = """
You are a product photographer's assistant. Examine this product photograph and
describe the product factually and concisely. Return ONLY a valid JSON object:

{
  "product_type": "string — what the product is, e.g. 'bifold cardholder'",
  "material": "string — apparent material, e.g. 'leather (verify with user)'",
  "primary_color": "string",
  "key_features": ["notable visible features"],
  "current_photo_issues": ["what is wrong with the current photo, e.g. 'tilted', 'cluttered background', 'uneven lighting'"],
  "uncertainties": ["anything you are not sure about and should confirm with the user"]
}

Be honest about uncertainty. Do not guess brand names. Return only the JSON.
""".strip()


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 2 — Context-informed enhancement (Turn 2)
# ══════════════════════════════════════════════════════════════════════════════
# Same as STUDIO_ENHANCE_PROMPT but with a slot for confirmed product context
# from Turn 1, improving fidelity.

STUDIO_ENHANCE_WITH_CONTEXT_PROMPT = """
Confirmed product details from the user:
{product_context}

Using the confirmed details above to guide accurate reproduction, transform this
amateur product photograph into a professional e-commerce studio listing image:

1. PERSPECTIVE: Straighten and present the product upright from a flattering
   front or three-quarter angle; correct tilt and skew.
2. BACKGROUND: Replace with a clean, seamless soft white / light neutral grey
   studio backdrop.
3. LIGHTING & FINISH: Soft, even professional studio lighting with a subtle
   natural soft shadow beneath the product.

CRITICAL PRESERVATION CONSTRAINTS:
- Preserve true shape, proportions, and real colours per the confirmed details.
- Do NOT invent, add, remove, or alter any features, labels, logos, or text.
- Reproduce the same physical product; only orientation, background, and
  lighting may change.

Apply any additional user adjustment if provided here: {user_adjustment}

Output a single, centered, high-quality studio product image.
""".strip()


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 2 — Placement suggestions (Turn 3, text step via GPT-4o)
# ══════════════════════════════════════════════════════════════════════════════

PLACEMENT_SUGGESTIONS_PROMPT = """
Based on this confirmed product:
{product_context}

Suggest 4 distinct, commercially effective placement / styling concepts for a
premium e-commerce or social listing of THIS product. For each, give a short
label and a one-line description. Return ONLY valid JSON:

{{
  "placements": [
    {{"label": "string — short name", "description": "string — one line", "scene_prompt": "string — a detailed prompt fragment describing the scene/surface/props for image generation"}}
  ]
}}

Tailor suggestions to the product type. Return only the JSON.
""".strip()


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 2 — Placement generation (Turn 3, image step via GPT-Image-1)
# ══════════════════════════════════════════════════════════════════════════════

PLACEMENT_GENERATE_PROMPT = """
Place this product into the following professional scene while keeping the
product itself perfectly intact and unaltered:

SCENE: {scene_prompt}

CRITICAL PRESERVATION CONSTRAINTS:
- Preserve the product's exact shape, proportions, colour, features, labels,
  logos, and text. Do not alter the product.
- Only the surrounding scene, surface, props, and lighting may change.
- Keep the product as the clear focal point, well-lit, with a natural shadow.

Output a single, high-quality lifestyle product image.
""".strip()

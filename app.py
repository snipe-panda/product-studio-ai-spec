"""
app.py — Streamlit UI for Product Studio AI.
All OpenAI calls go through image_pipeline.py — never called directly here.
"""

import base64
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from image_pipeline import enhance_image
from utils import b64_to_pil, pil_to_bytes, resize_image

load_dotenv()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Product Studio AI",
    page_icon="📸",
    layout="centered",
)

st.title("📸 Product Studio AI")
st.caption("Upload an amateur product photo → get a studio-quality listing image.")

# ── Sidebar controls ──────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Settings")

    model = st.selectbox(
        "Model",
        options=["gpt-image-1-mini", "gpt-image-2"],
        index=0,
        help="gpt-image-1-mini is cheapest for development. Use gpt-image-2 for final renders.",
    )

    quality = st.selectbox(
        "Quality",
        options=["low", "medium", "high"],
        index=0,
        help="Use 'low' while developing to keep costs down.",
    )

    size = st.selectbox(
        "Output size",
        options=["1024x1024", "1536x1024", "1024x1536"],
        index=0,
    )

    n_variations = st.slider(
        "Variations (n)",
        min_value=1,
        max_value=4,
        value=1,
        help="Number of enhanced images to generate per click. Each variation costs the same as one full call.",
    )
    if n_variations > 1:
        st.warning(f"⚠️ {n_variations} variations = {n_variations}× cost per click")

    st.divider()
    st.caption("💡 Cost note: each enhancement call costs ~$0.005 (mini/low) to ~$0.21 (gpt-image-2/high). Keep quality=low and n=1 during development.")

# ── File uploader ─────────────────────────────────────────────────────────────
st.subheader("Upload your product photo")
uploaded_file = st.file_uploader(
    "Choose a JPG or PNG file",
    type=["jpg", "jpeg", "png"],
    help="Max recommended size: ~10 MB. The image stays in memory — nothing is saved to disk.",
)

if uploaded_file is not None:
    st.success(f"Loaded: **{uploaded_file.name}** ({uploaded_file.size / 1024:.1f} KB)")

    with st.expander("🛠️ How it works under the hood (base64 round-trip)"):
        resized_dbg = resize_image(uploaded_file)
        w, h = resized_dbg.size
        st.write(f"Resized dimensions: **{w} × {h} px**")

        img_bytes_dbg = pil_to_bytes(resized_dbg)
        b64_dbg = base64.b64encode(img_bytes_dbg).decode("utf-8")
        st.write(f"Base64 length: **{len(b64_dbg):,} chars** (~{len(b64_dbg) / 1024:.1f} KB as text)")

        recovered = b64_to_pil(b64_dbg)
        st.image(recovered, caption="Recovered from base64 (should match above)", use_container_width=True)
        st.success("Round-trip OK" if recovered.size == resized_dbg.size else "Round-trip size mismatch!")

    # ── Enhance button ───────────────────────────────────────────────────────
    st.divider()
    if st.button("✨ Enhance", type="primary", use_container_width=True):
        # Reset the uploaded file pointer (it may have been read by the debug expander)
        uploaded_file.seek(0)
        resized = resize_image(uploaded_file)
        image_bytes = pil_to_bytes(resized, format="PNG")

        with st.spinner(f"Calling {model} ({quality} quality, n={n_variations})... this can take 15-30s"):
            result = enhance_image(
                image_bytes=image_bytes,
                model=model,
                size=size,
                quality=quality,
                n=n_variations,
            )

        st.session_state["result"] = result
        st.session_state["source_name"] = uploaded_file.name

    # ── Display: before/after side-by-side + downloads ───────────────────────
    if "result" in st.session_state:
        result = st.session_state["result"]
        if "error" in result:
            st.error(f"Enhancement failed: {result['error']}")
        else:
            st.divider()
            st.subheader("Before / After")

            source_stem = Path(st.session_state.get("source_name", "image")).stem
            images = result["images"]

            # First variation displayed side-by-side with the original
            col_before, col_after = st.columns(2)
            with col_before:
                st.caption("Before")
                uploaded_file.seek(0)
                st.image(uploaded_file, use_container_width=True)
            with col_after:
                st.caption("After")
                first_img = b64_to_pil(images[0])
                st.image(first_img, use_container_width=True)

                first_bytes = base64.b64decode(images[0])
                st.download_button(
                    label="⬇️ Download",
                    data=first_bytes,
                    file_name=f"studio_{source_stem}.png",
                    mime="image/png",
                    use_container_width=True,
                    key="dl_0",
                )

            # Additional variations in a grid below
            if len(images) > 1:
                st.divider()
                st.subheader(f"Additional variations ({len(images) - 1})")
                cols = st.columns(min(len(images) - 1, 3))
                for i, b64 in enumerate(images[1:], start=1):
                    with cols[(i - 1) % len(cols)]:
                        st.image(b64_to_pil(b64), use_container_width=True)
                        st.download_button(
                            label=f"⬇️ Variation {i + 1}",
                            data=base64.b64decode(b64),
                            file_name=f"studio_{source_stem}_v{i + 1}.png",
                            mime="image/png",
                            use_container_width=True,
                            key=f"dl_{i}",
                        )
else:
    st.info("Upload an image above to get started.")
    # Clear any stale result if the user removes their upload
    st.session_state.pop("result", None)
    st.session_state.pop("source_name", None)

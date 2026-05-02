"""Streamlit UI for Pixelle-Slides."""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pixelle_slides.core import generate_presentation


st.set_page_config(page_title="Pixelle-Slides", page_icon=None, layout="wide")
st.title("Pixelle-Slides")
st.caption("AI PPT generator: topic to outline to images to PPTX")

with st.sidebar:
    st.header("Settings")
    topic = st.text_input("Topic / 主题", value="人工智能在教育中的应用")
    slide_count = st.slider("Slide count", min_value=5, max_value=20, value=8)
    language = st.selectbox("Language", options=["zh", "en"], index=0)
    style = st.selectbox("Style", options=["business", "academic", "playful"], index=0)
    audience = st.text_input("Audience", value="高校教师与学生")
    run_btn = st.button("Generate", type="primary", use_container_width=True)

if run_btn:
    if not topic.strip():
        st.error("Please enter a topic.")
    else:
        progress_bar = st.progress(0.0)
        status = st.empty()

        def on_progress(msg: str, pct: float) -> None:
            progress_bar.progress(min(max(pct, 0.0), 1.0))
            status.info(msg)

        with st.spinner("Working..."):
            try:
                result = generate_presentation(
                    topic=topic,
                    slide_count=slide_count,
                    language=language,
                    style=style,
                    audience=audience,
                    progress=on_progress,
                )
            except Exception as exc:
                st.error(f"Generation failed: {exc}")
                st.stop()

        st.success("Presentation ready.")
        outline = result["outline"]

        with st.expander("Outline preview", expanded=True):
            st.markdown(f"**{outline.topic}** — {outline.subtitle}")
            for i, s in enumerate(outline.slides, start=1):
                st.markdown(f"### {i}. {s.title}")
                for b in s.bullets:
                    st.markdown(f"- {b}")
                if s.speaker_notes:
                    st.caption(s.speaker_notes)

        pptx_path: Path = result["pptx_path"]
        with open(pptx_path, "rb") as f:
            st.download_button(
                label="Download PPTX",
                data=f.read(),
                file_name=pptx_path.name,
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                use_container_width=True,
            )

        preview_dir: Path = result["preview_dir"]
        images = sorted(preview_dir.glob("*.png"))
        if images:
            st.subheader("Slide images")
            cols = st.columns(3)
            for i, img in enumerate(images):
                with cols[i % 3]:
                    st.image(str(img), caption=img.name, use_container_width=True)
else:
    st.info("Fill in the sidebar and click Generate.")

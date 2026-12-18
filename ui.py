"""Shared Streamlit layout and visual components."""

from base64 import b64encode
from pathlib import Path

import streamlit as st


ASSETS = Path(__file__).parent / "assets"
MODES = {
    "Image": ("image", "Image Detection", "Upload an image to detect and label objects automatically."),
    "Video": ("movie", "Video Detection", "Upload a video, then start detection to analyze each frame."),
    "Webcam": ("videocam", "Live Webcam", "Detect objects in real time using your camera."),
}


def svg_url(filename):
    encoded = b64encode((ASSETS / filename).read_bytes()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def setup_page():
    st.set_page_config(page_title="Smart Vision AI", page_icon=":material/center_focus_strong:", layout="wide")
    st.html(ASSETS / "studio.css")
    st.html(f"<style>:root {{--signal: url({svg_url('signal.svg')})}}</style>")


def show_header(model):
    device = getattr(model.predictor, "device", None) or model.device
    processor = "GPU" if device.type in {"cuda", "mps"} else device.type.upper()
    st.html(f"""
        <header class="studio">
          <div class="brand"><img src="{svg_url('vision.svg')}" width="48" alt="">
            <div>Smart Vision <span>AI</span><small>Computer Vision Studio</small></div>
          </div>
          <div class="hardware">
            <span><i></i>YOLOv8 Nano</span>
            <span title="Model device">
              <img src="{svg_url('chip.svg')}" width="17" alt="">{processor}
            </span>
          </div>
        </header>
    """)


def sidebar(class_count):
    with st.sidebar:
        st.markdown(":material/grid_view: **Workspace**")
        mode = st.radio(
            "Detection mode", list(MODES), key="modes", width="stretch",
            label_visibility="collapsed",
            format_func=lambda m: f":material/{MODES[m][0]}: {MODES[m][1]}",
        )
        st.divider()
        st.markdown(":material/tune: **Detection settings**")
        confidence = st.slider("Confidence threshold", 0.10, 1.0, 0.25, 0.05)
        iou = st.slider("IoU threshold", 0.10, 1.0, 0.45, 0.05)
        st.divider()
        st.html(f"""
            <div class="model-card">
              <small>Active model</small>
              <div>
                <img src="{svg_url('cube.svg')}" width="42" alt="">
                <div>YOLOv8 Nano<small>{class_count} object classes</small></div>
              </div>
            </div>
        """)
    return mode, confidence, iou


def workspace_title(mode):
    _, title, description = MODES[mode]
    st.html(f'<div class="workspace"><h1>{title}</h1><p>{description}</p></div>')


def upload(mode):
    image = mode == "Image"
    return st.file_uploader(
        "Upload an image" if image else "Upload a video",
        type=["jpg", "jpeg", "png"] if image else ["mp4", "avi", "mov"],
        key=f"upload-{mode.lower()}", label_visibility="collapsed",
    )


def preview(title, icon, output=False):
    """Return the body of a preview card for media or an empty state."""
    key = "output" if output else "original"
    with st.container(key=key, border=True, gap=None):
        st.markdown(f":material/{icon}: **{title}**")
        return st.container()


def placeholder(icon, message):
    with st.container(key=f"placeholder-{icon}", horizontal_alignment="center", gap=None):
        st.markdown(f":material/{icon}:")
        st.markdown(message)

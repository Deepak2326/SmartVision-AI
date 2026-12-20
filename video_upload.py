"""Receive one video per Streamlit session over the existing WebSocket."""

from base64 import b64decode
from io import BytesIO
from pathlib import Path

import streamlit as st


ASSETS = Path(__file__).parent / "assets"
CHUNK_SIZE = 768 * 1024  # 1 MiB after base64 encoding
MAX_SIZE = st.get_option("server.maxUploadSize") * 1024 * 1024
FORMATS = (".mp4", ".mov", ".avi")

_uploader = st.components.v2.component(
    "video_transfer",
    html=(ASSETS / "video_upload.html").read_text(encoding="utf-8"),
    js=(ASSETS / "video_upload.js").read_text(encoding="utf-8"),
    isolate_styles=False,
)


def receive_chunk(event, current):
    """Accept only contiguous chunks from the selected file. Never use its name as a path."""
    if not isinstance(event, dict):
        raise ValueError
    if event.get("action") == "clear":
        return None

    name, size = event["name"], event["size"]
    offset, upload_id = event["offset"], event["id"]
    if not (isinstance(name, str) and len(name) <= 255 and name.lower().endswith(FORMATS)
            and isinstance(upload_id, str) and 0 < len(upload_id) <= 64
            and type(size) is int and 0 < size <= MAX_SIZE
            and type(offset) is int and 0 <= offset < size):
        raise ValueError

    if offset == 0:
        current = {"id": upload_id, "name": name, "size": size, "file": BytesIO()}
    if not current or (current["id"], current["name"], current["size"]) != (upload_id, name, size):
        raise ValueError

    stream = current["file"]
    expected = min(CHUNK_SIZE, size - offset)
    payload = event["payload"]
    if stream.tell() != offset or not isinstance(payload, str) or len(payload) != 4 * ((expected + 2) // 3):
        raise ValueError
    chunk = b64decode(payload, validate=True)
    if len(chunk) != expected:
        raise ValueError
    stream.write(chunk)
    return current


def _on_transfer():
    state = st.session_state
    try:
        state.video_upload = receive_chunk(state.video_transport.chunk, state.get("video_upload"))
        state.pop("video_upload_error", None)
    except (KeyError, ValueError, TypeError):
        state.pop("video_upload", None)
        state.video_upload_error = "The video transfer was interrupted. Select the file again."


def upload_video():
    """Acknowledge each write before asking the browser to read the next slice."""
    current = st.session_state.get("video_upload")
    data = {"limit": MAX_SIZE, "chunkSize": CHUNK_SIZE, "error": st.session_state.get("video_upload_error")}
    if current:
        data.update(id=current["id"], name=current["name"], size=current["size"],
                    received=current["file"].tell())
    _uploader(key="video_transport", data=data, on_chunk_change=_on_transfer)
    if current and data["received"] == data["size"]:
        return current["file"]
    return None

"""Smart Vision AI — run with streamlit run app.py."""

import time
from io import BytesIO

import av
import cv2
import numpy as np
import streamlit as st
from streamlit_webrtc import webrtc_streamer

import ui
from analytics import show_analytics
from video_upload import upload_video
from detector import detect_objects, model


def process_video(video_bytes, confidence, iou):

    output = BytesIO()
    all_detections = []

    with av.open(BytesIO(video_bytes)) as input_video:

        input_stream = input_video.streams.video[0]

        with av.open(
            output, mode="w", format="mp4"
        ) as output_video:

            output_stream = output_video.add_stream(
                "libx264",
                rate=input_stream.average_rate or 30
            )

            output_stream.width = input_stream.width // 2 * 2
            output_stream.height = input_stream.height // 2 * 2
            output_stream.pix_fmt = "yuv420p"

            for frame in input_video.decode(video=0):

                image = frame.to_ndarray(format="bgr24")

                detected_frame, detections = detect_objects(
                    image, confidence, iou
                )

                all_detections.extend(detections)

                detected_frame = cv2.resize(
                    detected_frame,
                    (
                        output_stream.width,
                        output_stream.height
                    )
                )

                new_frame = av.VideoFrame.from_ndarray(
                    detected_frame,
                    format="bgr24"
                )

                for packet in output_stream.encode(new_frame):
                    output_video.mux(packet)

            for packet in output_stream.encode():
                output_video.mux(packet)

    return output.getvalue(), all_detections


def show_image(confidence, iou):
    uploaded_file = ui.upload_image()
    left, right = st.columns(2)
    with left:
        original = ui.preview("Original image", "image")
    with right:
        annotated = ui.preview("Detected image", "center_focus_strong", output=True)

    if uploaded_file is None:
        with original:
            ui.placeholder("panorama", "Your image will appear here")
        with annotated:
            ui.placeholder("filter_center_focus", "Waiting for detection")
        return

    file_bytes = np.frombuffer(uploaded_file.getvalue(), np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR) if file_bytes.size else None
    if image is None:
        st.error("This image could not be read. Choose a valid JPEG or PNG file.")
        return

    original.image(image, channels="BGR", width="stretch")
    with annotated:
        with st.spinner("Detecting objects…"):
            detected_image, detections = detect_objects(image, confidence, iou)
        st.image(detected_image, channels="BGR", width="stretch")

    success, encoded_image = cv2.imencode(".jpg", detected_image)
    if success:
        st.download_button(
            "Download detected image", encoded_image.tobytes(),
            file_name="detected_image.jpg", mime="image/jpeg",
            icon=":material/download:", type="primary", on_click="ignore",
        )
    else:
        st.warning("The detected image could not be saved as a JPEG.")
    show_analytics(detections)


def show_video(confidence, iou):
    uploaded_video = upload_video()
    left, right = st.columns(2)
    with left:
        original = ui.preview("Original video", "movie")
    with right:
        annotated = ui.preview("Detected video", "center_focus_strong", output=True)

    if uploaded_video is None:
        with original:
            ui.placeholder("video_library", "Your video will appear here")
        with annotated:
            ui.placeholder("filter_center_focus", "Waiting for detection")
        return

    video_bytes = uploaded_video.getvalue()
    original.video(video_bytes)
    video_key = (hash(video_bytes), confidence, iou)

    if st.button("Start Detection", icon=":material/play_arrow:", type="primary"):
        with annotated, st.spinner("Processing video frame by frame…", show_time=True):
            try:
                result_video, detections = process_video(video_bytes, confidence, iou)
            except (av.FFmpegError, IndexError, ValueError, cv2.error):
                st.error("Cannot process this video. Check the file or try an H.264 MP4.")
                return
            if not result_video:
                st.error("This video contains no readable frames. Choose another file.")
                return
            st.session_state["video_result"] = (video_key, result_video, detections)

    saved_result = st.session_state.get("video_result")
    if not saved_result or saved_result[0] != video_key:
        with annotated:
            ui.placeholder("filter_center_focus", "Select Start Detection to process this video")
        return

    _, result_video, detections = saved_result
    annotated.video(result_video)
    st.download_button(
        "Download Video", result_video,
        file_name="detected_video.mp4", mime="video/mp4",
        icon=":material/download:", type="primary", on_click="ignore",
    )
    st.info(
        "Counts include detections across all frames. The same object can be counted "
        "in multiple frames. Unique objects are not tracked.", icon=":material/info:",
    )
    show_analytics(detections)


def show_webcam(confidence, iou):
    def video_frame_callback(frame):

        start_time = time.perf_counter()

        image = frame.to_ndarray(format="bgr24")

        detected_image, detections = detect_objects(
            image, confidence, iou
        )

        fps = 1 / max(
            time.perf_counter() - start_time,
            0.000001
        )

        cv2.putText(
            detected_image,
            f"Processing FPS: {fps:.1f}",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.putText(
            detected_image,
            f"Objects: {len(detections)}",
            (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        return av.VideoFrame.from_ndarray(
            detected_image,
            format="bgr24"
        )

    context = webrtc_streamer(
        key="smart-vision-webcam",
        video_frame_callback=video_frame_callback,
        media_stream_constraints={
            "video": True,
            "audio": False
        },
        async_processing=True
    )

    if context.state.playing:
        st.success("Camera connected. Object count and processing FPS appear on the live feed.",
                   icon=":material/videocam:")
    elif context.state.signalling:
        st.info("Connecting to the camera… Allow camera access when prompted.", icon=":material/sync:")
    else:
        st.caption("Select Start and allow camera access. If the feed does not connect, "
                   "check browser permissions and use HTTPS or localhost. Audio is off.")


def main():
    ui.setup_page()
    mode, confidence, iou = ui.sidebar(len(model.names))
    ui.show_header(model)
    ui.workspace_title(mode)

    if mode != "Video":
        st.session_state.pop("video_upload", None)
        st.session_state.pop("video_upload_error", None)

    if mode == "Image":
        show_image(confidence, iou)
    elif mode == "Video":
        show_video(confidence, iou)
    else:
        with st.container(border=True, key="camera"):
            st.markdown(":material/videocam: **Camera feed**")
            show_webcam(confidence, iou)


if __name__ == "__main__":
    main()

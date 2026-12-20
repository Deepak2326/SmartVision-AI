<p align="center">
  <img src="assets/vision.svg" width="64" alt="Smart Vision AI logo">
</p>

# Smart Vision AI

Smart Vision AI is a Streamlit dashboard for detecting objects in photos, videos, and live webcam feeds. It uses **YOLOv8 Nano** to recognize 80 COCO object classes, draw labeled bounding boxes, and summarize detections in interactive charts.

The included model runs on CPU. You can start with a photo and the default settings without training a model or configuring an API key.

## Detection modes

| Workspace | Input | How to use it | Output |
| --- | --- | --- | --- |
| **Image Detection** | JPG, JPEG, PNG | Drop an image into the uploader. Detection starts automatically. | Original and annotated previews, JPEG download, analytics |
| **Video Detection** | MP4, AVI, MOV | Preview the video and select **Start Detection**. | Annotated H.264 MP4, playback, analytics across frames |
| **Live Webcam** | Browser camera | Select **Start**, allow camera access, and select **Stop** when finished. | Live annotations, object count for the current frame, processing FPS |

## Quick start

Use Python 3.11 and run the commands from the project folder containing `app.py`. The local setup was tested on Windows with Python 3.11.9 and Streamlit 1.68.0.

### 1. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS or Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install the dependencies and start Streamlit

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed in the terminal, usually `http://localhost:8501`. Press `Ctrl+C` in the terminal to stop the server.

The app loads [`models/yolov8n.pt`](models/yolov8n.pt) using a relative path. Keep the weights in that location and launch Streamlit from the project root.

### 3. Try a first detection

Choose **Image Detection** and upload a clear street photo. Compare the two previews, then raise the confidence threshold to see which boxes remain. Use **Download detected image** to save the annotated JPEG. When the model finds objects, **Download CSV report** saves the individual predictions.

## Adjusting detection settings

Both sidebar sliders range from `0.10` to `1.00` in steps of `0.05`.

| Setting | Default | When to adjust it |
| --- | --- | --- |
| Confidence threshold | `0.25` | Raise it to filter out lower-confidence predictions. Lower it if the model misses objects. |
| IoU threshold | `0.45` | Intersection over Union measures how much two boxes overlap. Lower the threshold to suppress overlapping boxes of the same class more aggressively. Raise it if overlapping objects of the same class lose valid boxes. |

Image detection updates when a slider changes. For video, select **Start Detection** again to process the clip with the new settings.

## Reading the results

- **Total detections** counts all predicted boxes that remain after filtering.
- **Unique classes** counts distinct labels such as `person`, `bus`, and `car`.
- **Average confidence** is the mean of the reported confidence percentages. Measuring accuracy requires comparing predictions with labeled examples.

The bar chart shows counts by class. The donut chart shows each class's share of all detections. The details table and `detection_report.csv` contain one row per detection, with `Object` and `Confidence` columns. If no objects are found, the dashboard shows zero totals and skips the charts and CSV export.

> **Video counts include repeated appearances.** A person detected in 30 frames contributes 30 detections and one unique class. The app does not track identities across frames. The CSV contains no timestamps or frame numbers.

## Video and webcam notes

- **Video uploads** — The uploader sends 768 KiB chunks over the current Streamlit connection. The server checks the order and length of each chunk before enabling **Start Detection**. Keep the tab open until the file shows **Ready**. Use **Cancel** to stop a transfer or **Remove** to choose another file. The default file limit is 200 MiB. Large clips can still exceed a hosted session's memory or processing time.
- **Saved results** — Streamlit keeps the latest processed video in the current session. Its preview and downloads appear when the uploaded file and both thresholds match that result. Download it before processing another clip or ending the session.
- **Video export** — The app processes every frame and writes a silent MP4. Longer clips take more time and memory, especially on CPU.
- **Live performance** — Processing FPS is calculated from the time spent converting and analyzing the current frame. Camera capture and network delays can affect the frame rate you see.
- **Camera access** — Use localhost or HTTPS and allow camera access in the browser. The WebRTC stream requests video only. Inference runs on the machine hosting Streamlit.

## Project structure

| File | Purpose |
| --- | --- |
| [`app.py`](app.py) | Streamlit entry point, image and video workflows, session state, and WebRTC callback |
| [`detector.py`](detector.py) | Loads YOLOv8 Nano, runs predictions, and returns annotations and confidence scores |
| [`video_upload.py`](video_upload.py) | Video transfer, validation, and per-session assembly using the uploader in `assets/` |
| [`ui.py`](ui.py) | Header, sidebar, upload controls, and preview cards |
| [`analytics.py`](analytics.py) | pandas summaries, Plotly charts, detection table, and CSV export |
| [`assets/`](assets/) | Dashboard CSS, logo, and SVG illustrations |
| [`.streamlit/config.toml`](.streamlit/config.toml) | Streamlit theme and toolbar settings |
| [`models/yolov8n.pt`](models/yolov8n.pt) | Pretrained Ultralytics YOLOv8 Nano weights |
| [`requirements.txt`](requirements.txt) | Python dependencies |

## Troubleshooting

| Problem | What to try |
| --- | --- |
| `streamlit` is not recognized | Activate the virtual environment and run `python -m streamlit run app.py`. |
| The model fails to load | Check that the working directory contains `app.py` and the file `models/yolov8n.pt`. |
| A video fails to preview or process | Try a short MP4 encoded with H.264. Browser playback support depends on the codec as well as the file extension. |
| The webcam does not connect | Check camera permissions, select the correct device, and close other apps using the camera. |

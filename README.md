# Clean BG Studio

## Generate website ready display images

Drag-drop web app that cuts product photos out of their background and composites them onto a clean cream canvas. Outputs centered, web-ready JPEGs under 1 MB.

## Stack

- **FastAPI** (Python) + plain HTML/JS frontend (no framework, no build step)
- **rembg** (`isnet-general-use` model) for subject segmentation
- **Pillow + NumPy + SciPy** for compositing and robust bbox (largest-connected-component, so stray matte specks don't offset centering)

## Run locally

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

Open <http://localhost:8000>.

## Run with Docker

```bash
docker build -t clean-bg-studio .
docker run -p 8000:8000 clean-bg-studio
```

The build pre-downloads the `isnet-general-use` model (~175 MB) into the image, so the first HTTP request is fast (no cold-start model download).

## Deploy later

The image is portable to any container host. Approx resource profile:

- ~1 GB RAM
- CPU-only inference: ~1–3 s per image
- Scales horizontally behind any load balancer

A starter `fly.toml` is included for `fly launch` / `fly deploy`.

## API

- `GET /` — web UI
- `GET /health` — liveness
- `POST /api/process` (multipart `file=<image>`) — returns processed JPEG bytes

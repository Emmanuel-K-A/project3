# Flask Image Processor API

A small REST API for processing images with Flask + Pillow.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/metadata` | Return image metadata as JSON |
| POST | `/process/resize` | Resize (`width`, `height`) |
| POST | `/process/grayscale` | Convert to grayscale |
| POST | `/process/blur` | Gaussian blur (`radius`) |
| POST | `/process/rotate` | Rotate (`degrees`) |
| POST | `/process/thumbnail` | Thumbnail (`size`) |

All processing endpoints accept a multipart form field named `image`
and an optional `output_format` (`PNG`, `JPEG`, `WEBP`).

## Run locally

```bash
pip install -r requirements.txt
python wsgi.py

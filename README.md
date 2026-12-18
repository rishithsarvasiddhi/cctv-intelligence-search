# CCTV Intelligence Search

Natural-language search over CCTV video archives using computer vision and vision-language models.

> **Status:** early development. The repository currently contains the project scaffold; the end-to-end search pipeline and web application are not implemented yet.

## Planned MVP

1. Ingest a user-provided video.
2. Sample frames and retain source timestamps.
3. Detect objects and optionally track them across frames.
4. Encode sampled frames with an image-text model.
5. Search indexed frames with a natural-language query.
6. Show ranked evidence frames and timestamps in a local web interface.

The first version focuses on visual similarity (for example, “a person wearing a blue shirt” or “a white car”). Temporal/action queries will only be supported when explicit tracking or temporal logic has been implemented and validated.

## Planned stack

- Python 3.11
- OpenCV / FFmpeg for video handling
- Ultralytics YOLO for object detection and tracking
- OpenCLIP for image-text embeddings
- NumPy for initial similarity search; SQLite for metadata
- Streamlit for the local interface

No paid APIs or cloud services are required by the planned local-first workflow.

## Getting started (Windows, native Python)

Create and activate a Python 3.11 virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Install PyTorch with a CUDA build compatible with your NVIDIA driver by following the [official PyTorch selector](https://pytorch.org/get-started/locally/). Then install the project dependencies:

```powershell
pip install -r requirements.txt
pip install -e .
```

Run tests:

```powershell
python -m pytest
```

## Docker (CPU-only development environment)

Docker is an alternative reproducible environment for contributors who do not need GPU acceleration. From the repository root:

```bash
docker build -t cctv-intelligence-search .
docker run --rm cctv-intelligence-search
```

The current image runs the test suite by default. It does **not** launch a web app yet because the application entry point is still under development. See [Docker documentation](docs/DOCKER.md) for details and GPU limitations.

For NVIDIA GPU development, use the native setup above for now. A separate CUDA-enabled container can be added once the application pipeline is ready.

## Project layout

```text
src/cctv_search/
  video/        # video validation and frame sampling
  detection/    # object detection and tracking
  embeddings/   # image-text feature extraction
  search/       # similarity retrieval and ranking
  storage/      # SQLite metadata and index persistence
tests/
data/           # local media and generated indexes (git-ignored)
```

## Data and privacy

Do not commit CCTV footage, extracted frames, embeddings, database files, credentials, or other sensitive data. Keep datasets local unless you have permission to share them. Follow applicable privacy, retention, and surveillance laws.

## Development plan

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for the staged implementation plan and MVP boundaries.

## License

MIT. See [LICENSE](LICENSE).

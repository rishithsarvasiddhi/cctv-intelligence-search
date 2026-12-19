# CCTV Intelligence Search

Natural-language search over CCTV video archives using computer vision and vision-language models.

> **Status:** early development. The repository currently contains the project scaffold and video ingestion; the end-to-end search pipeline and web application are not implemented yet.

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

## Getting started

### Option A: Docker (recommended for team development)

Docker provides the Python environment inside a container. Contributors using Docker only need a regular cloned repository folder; they do not need to install Python or create a host virtual environment.

Clone the repository:

```bash
git clone https://github.com/rishithsarvasiddhi/cctv-intelligence-search.git
cd cctv-intelligence-search
```

For machines without an NVIDIA GPU, pull and start the CPU image:

```bash
docker compose -f compose.cpu.yaml pull
docker compose -f compose.cpu.yaml run --rm --no-build dev
```

For NVIDIA GPU machines with Docker GPU passthrough configured, pull and start the CUDA image:

```bash
docker compose -f compose.cuda.yaml pull
docker compose -f compose.cuda.yaml run --rm --no-build dev
```

Both commands open a development shell with the repository mounted at `/workspace`. Run tests inside the shell with:

```bash
python -m pytest -v
```

To build locally from source instead of pulling the published image, use `docker compose -f compose.cpu.yaml build` or `docker compose -f compose.cuda.yaml build` before running the corresponding Compose service without `--no-build`.

See [Docker development environments](docs/DOCKER.md) for prerequisites, GPU verification, and troubleshooting.

### Option B: Native Python 3.11

If you prefer not to use Docker, create and activate a virtual environment.

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Install PyTorch with a CUDA build compatible with your NVIDIA driver by following the [official PyTorch selector](https://pytorch.org/get-started/locally/). Then install the project dependencies:

```powershell
python -m pip install -r requirements.txt
python -m pip install -e .
```

Run tests:

```powershell
python -m pytest -v
```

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

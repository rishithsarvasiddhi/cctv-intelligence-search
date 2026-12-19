# Docker development environments

Docker gives contributors a consistent Python 3.11 environment without requiring a
Python installation or virtual environment on the host. The repository is bind-mounted
into the container, so edits made in the host editor are immediately visible inside it.

The repository provides two development variants:

- **CPU**: works on machines without an NVIDIA GPU.
- **CUDA**: uses CUDA-enabled PyTorch for NVIDIA GPU inference.

These are development environments; opening a container starts a shell, not a web app.
The GitHub Actions publishing workflow publishes both images to GitHub Container Registry
(GHCR) when changes are pushed to `main`.

## Requirements

- Docker Desktop (Windows/macOS) or Docker Engine with the Compose plugin (Linux).
- Internet access to pull the image.
- Enough disk space for PyTorch and the computer-vision dependencies.

You do **not** need to install Python or create a host-side `.venv` when using Docker.

## Get the published image (recommended)

Clone the repository first so you have the Compose files and source code:

```bash
git clone https://github.com/rishithsarvasiddhi/cctv-intelligence-search.git
cd cctv-intelligence-search
```

For a machine without an NVIDIA GPU:

```bash
docker compose -f compose.cpu.yaml pull
docker compose -f compose.cpu.yaml run --rm --no-build dev
```

For a supported NVIDIA GPU with Docker GPU passthrough configured:

```bash
docker compose -f compose.cuda.yaml pull
docker compose -f compose.cuda.yaml run --rm --no-build dev
```

The first command downloads the prebuilt image. The second starts a shell inside the
container at `/workspace`, with the cloned repository mounted there. Run the test suite
inside the shell with:

```bash
python -m pytest -v
```

Exit the shell with `exit`. The container is removed after each `run --rm`; the
downloaded image remains available for later sessions.

If GHCR reports that the package is private, the package owner must change its visibility
to **Public** in the package settings. For a private package, contributors need permission
and must authenticate with `docker login ghcr.io` before pulling.

## Build locally instead

If you want to build the image from your checked-out source instead of pulling the
published image, use the build configuration already included in each Compose file.

CPU:

```bash
docker compose -f compose.cpu.yaml build
docker compose -f compose.cpu.yaml run --rm dev
```

CUDA:

```bash
docker compose -f compose.cuda.yaml build
docker compose -f compose.cuda.yaml run --rm dev
```

## NVIDIA CUDA host prerequisites

- A supported NVIDIA GPU and a sufficiently recent NVIDIA driver.
- Docker configured for NVIDIA GPU passthrough.
- On Linux, install and configure the NVIDIA Container Toolkit.
- On Windows, use Docker Desktop with the WSL 2 backend and current NVIDIA/WSL GPU
  support. GPU passthrough depends on the host's Docker Desktop and driver setup.

Verify GPU access inside the CUDA container:

```bash
python -c "import torch; print('PyTorch:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'not detected')"
```

If CUDA is unavailable, check the host driver and Docker GPU passthrough before
debugging project code. The CUDA image can be pulled on a machine without a GPU, but it
can only use CUDA when run on a correctly configured NVIDIA host.

The CUDA image pins the PyTorch and torchvision versions used in the project's verified
native Windows CUDA setup. The container still needs a compatible host driver; the CUDA
wheel does not install or replace that driver.

## Which environment should I use?

| Contributor's machine | Recommended environment |
| --- | --- |
| No NVIDIA GPU | CPU |
| NVIDIA GPU and working Docker GPU passthrough | CUDA |
| NVIDIA GPU but Docker GPU passthrough unavailable | Native Python 3.11 + CUDA PyTorch |

For native development, follow the Windows setup in the main README and create a
Python virtual environment. For Docker development, a regular cloned repository folder
is sufficient; the Python environment lives inside the container.

## Working with local video

Keep test videos in a local folder such as `sample_videos/`. The repository's
`.dockerignore` excludes video files from image builds, but the whole working tree is
bind-mounted at runtime, so local files remain accessible at `/workspace/sample_videos`.
Do not commit CCTV footage, extracted frames, embeddings, databases, model weights,
credentials, or other private artifacts.

## Published tags

The publishing workflow maintains these moving tags:

- `ghcr.io/rishithsarvasiddhi/cctv-intelligence-search:cpu`
- `ghcr.io/rishithsarvasiddhi/cctv-intelligence-search:cuda`

It also publishes commit-specific tags (`cpu-<commit-sha>` and
`cuda-<commit-sha>`) so a particular build can be identified and pinned.

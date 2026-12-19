# Docker development environments

Docker gives contributors a consistent Python 3.11 environment without requiring a
Python installation or virtual environment on the host. The repository is bind-mounted
into the container, so edits made in the host editor are immediately visible inside it.

The repository provides two development variants:

- **CPU**: works on machines without an NVIDIA GPU.
- **CUDA**: uses CUDA-enabled PyTorch for NVIDIA GPU inference.

These are development environments, not published registry images. Each contributor
builds the selected image locally for now. The application pipeline and web interface
are still under development; opening a container starts a shell, not a web app.

## Requirements

- Docker Desktop (Windows/macOS) or Docker Engine with the Compose plugin (Linux).
- Internet access for the first image build.
- Enough disk space for PyTorch and the computer-vision dependencies.

You do **not** need to install Python or create a host-side `.venv` when using Docker.

## CPU development

From the repository root:

```bash
docker compose -f compose.cpu.yaml build
docker compose -f compose.cpu.yaml run --rm dev
```

You will get a shell inside the container at `/workspace`. Your repository files are
mounted there. Run the test suite with:

```bash
python -m pytest -v
```

You can also run tests directly without opening an interactive shell:

```bash
docker compose -f compose.cpu.yaml run --rm dev python -m pytest -v
```

Exit the shell with `exit`. The container is removed after each `run --rm`; the
locally built image remains available for the next session.

## NVIDIA CUDA development

### Host prerequisites

- A supported NVIDIA GPU and a sufficiently recent NVIDIA driver.
- Docker configured for NVIDIA GPU passthrough.
- On Linux, install and configure the NVIDIA Container Toolkit.
- On Windows, use Docker Desktop with the WSL 2 backend and current NVIDIA/WSL GPU
  support. GPU passthrough depends on the host's Docker Desktop and driver setup.

Build and open the CUDA environment:

```bash
docker compose -f compose.cuda.yaml build
docker compose -f compose.cuda.yaml run --rm dev
```

Verify that the container can see the GPU:

```bash
python -c "import torch; print('PyTorch:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'not detected')"
```

If CUDA is unavailable, check the host driver and Docker GPU passthrough before
debugging project code. The CUDA image can build on a machine without a GPU, but it
can only use CUDA when run on a correctly configured NVIDIA host.

The CUDA image currently pins the same PyTorch and torchvision versions used in the
verified native Windows CUDA setup. The container still needs a compatible host driver;
the CUDA wheel does not install or replace that driver.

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

## Image publishing

The current workflow builds and validates both variants in GitHub Actions but does not
publish them to a container registry. Publishing versioned CPU and CUDA images to GHCR
can be added after the team has validated these development environments.

# Docker development environment

Docker provides a reproducible **CPU-only** Python environment. It is intended for development and running the current test suite. The application and video-search pipeline are not implemented yet, so this image does not launch a web interface.

## Requirements

- Docker Desktop on Windows/macOS, or Docker Engine on Linux.
- Internet access while building the image.

## Build

From the repository root:

```bash
docker build -t cctv-intelligence-search .
```

The image installs Python 3.11, the CPU build of PyTorch, and the dependencies in `requirements.txt`.

## Run the tests

```bash
docker run --rm cctv-intelligence-search
```

The default container command runs `python -m pytest`.

To open a shell instead:

```bash
docker run --rm -it --entrypoint bash cctv-intelligence-search
```

## GPU support

This starter image deliberately uses CPU-only PyTorch so it can run on machines without NVIDIA GPUs. It does not provide GPU acceleration.

A future NVIDIA image can use a CUDA-enabled PyTorch build and Docker's NVIDIA runtime. GPU passthrough requires a compatible NVIDIA driver on the host and NVIDIA Container Toolkit (on Linux; Docker Desktop GPU support has platform-specific constraints). The Windows native Python/CUDA setup in the main README remains the recommended route for using the project's GPU during development.

## Media and privacy

The `.dockerignore` file excludes local video, extracted frames, datasets, indexes, model files, databases, and secrets from the image build context. Do not bake CCTV footage or private artifacts into an image.

When the application is implemented, we can add a runtime volume mount for a local media directory and a Streamlit service command.

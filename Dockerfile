FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/workspace/src

WORKDIR /workspace

# Runtime libraries required by OpenCV and video tooling.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libglib2.0-0 \
    libgl1 \
    libsm6 \
    libxext6 \
    libxrender1 \
    bash \
    && rm -rf /var/lib/apt/lists/*

# CPU-only PyTorch keeps this image usable on machines without NVIDIA hardware.
RUN python -m pip install --upgrade pip \
    && python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt pyproject.toml README.md LICENSE ./
COPY src ./src
COPY tests ./tests

RUN python -m pip install -r requirements.txt \
    && python -m pip install --no-deps -e .

# Compose bind-mounts the working tree here so contributors can edit on the host.
CMD ["bash"]

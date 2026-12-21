"""Image and text embedding generation using loaded OpenCLIP components."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import numpy as np
import torch
from PIL import Image
from torch.nn import functional as F

from .openclip import OpenCLIPComponents


def _normalise_features(features: torch.Tensor) -> np.ndarray:
    """L2-normalise feature rows and return a CPU float32 NumPy array."""
    return F.normalize(features.float(), p=2, dim=-1).cpu().numpy()


def embed_images(
    image_paths: Iterable[str | Path],
    components: OpenCLIPComponents,
    batch_size: int = 32,
) -> np.ndarray:
    """Embed image files in batches.

    Returns a float32 array shaped (N, D), with each row L2-normalised.
    """
    if batch_size <= 0:
        raise ValueError("batch_size must be greater than zero.")

    paths = [Path(path) for path in image_paths]
    if not paths:
        raise ValueError("At least one image path is required.")

    batches: list[np.ndarray] = []
    with torch.inference_mode():
        for start in range(0, len(paths), batch_size):
            tensors = []
            for path in paths[start : start + batch_size]:
                if not path.is_file():
                    raise FileNotFoundError(f"Image not found: {path}")
                with Image.open(path) as image:
                    tensors.append(components.preprocess(image.convert("RGB")))
            image_batch = torch.stack(tensors).to(components.device)
            batches.append(
                _normalise_features(components.model.encode_image(image_batch))
            )

    return np.concatenate(batches, axis=0)


def embed_text(text: str, components: OpenCLIPComponents) -> np.ndarray:
    """Embed one natural-language query as a normalised float32 vector."""
    if not text or not text.strip():
        raise ValueError("text must not be empty.")

    tokens = components.tokenizer([text]).to(components.device)
    with torch.inference_mode():
        features = components.model.encode_text(tokens)
    return _normalise_features(features)[0]

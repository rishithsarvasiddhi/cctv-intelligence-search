"""OpenCLIP model initialization and device selection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import open_clip
import torch


@dataclass
class OpenCLIPComponents:
    """Loaded OpenCLIP model and its preprocessing utilities."""

    model: Any
    preprocess: Any
    tokenizer: Any
    device: torch.device


def load_model(
    device: str | torch.device | None = None,
    model_name: str = "ViT-B-32",
    pretrained: str = "laion2b_s34b_b79k",
) -> OpenCLIPComponents:
    """Load OpenCLIP and select CUDA automatically when available.

    Args:
        device: Explicit device (for example, "cuda" or "cpu"). If omitted,
            CUDA is selected when available, otherwise CPU.
        model_name: OpenCLIP model architecture.
        pretrained: Name of the pretrained checkpoint to load.

    Returns:
        The model, image preprocessing transform, tokenizer, and device.

    Raises:
        RuntimeError: If CUDA is explicitly requested but unavailable.
    """

    if device is None:
        selected_device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )
    else:
        selected_device = torch.device(device)

    if selected_device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested, but CUDA is not available.")

    model, _, preprocess = open_clip.create_model_and_transforms(
        model_name,
        pretrained=pretrained,
    )
    model = model.to(selected_device)
    model.eval()

    tokenizer = open_clip.get_tokenizer(model_name)

    return OpenCLIPComponents(
        model=model,
        preprocess=preprocess,
        tokenizer=tokenizer,
        device=selected_device,
    )

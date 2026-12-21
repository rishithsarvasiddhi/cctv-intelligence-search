from types import SimpleNamespace

import numpy as np
import pytest
import torch
from PIL import Image

from cctv_search.embeddings.openclip import OpenCLIPComponents
from cctv_search.embeddings.generation import embed_images, embed_text


class FakeEncoder:
    def __init__(self):
        self.image_batch_sizes = []

    def encode_image(self, images):
        self.image_batch_sizes.append(images.shape[0])
        vector = torch.arange(1, 513, dtype=torch.float32, device=images.device)
        return vector.unsqueeze(0).repeat(images.shape[0], 1)

    def encode_text(self, tokens):
        vector = torch.arange(1, 513, dtype=torch.float32, device=tokens.device)
        return vector.unsqueeze(0).repeat(tokens.shape[0], 1)


@pytest.fixture
def components():
    model = FakeEncoder()
    return OpenCLIPComponents(
        model=model,
        preprocess=lambda image: torch.zeros(3, 224, 224),
        tokenizer=lambda texts: torch.ones(len(texts), 77, dtype=torch.long),
        device=torch.device("cpu"),
    )


def test_embed_images_batches_and_normalises(tmp_path, components):
    paths = []
    for index in range(5):
        path = tmp_path / f"frame-{index}.jpg"
        Image.new("RGB", (32, 32), color=(index, index, index)).save(path)
        paths.append(path)

    vectors = embed_images(paths, components, batch_size=2)

    assert vectors.shape == (5, 512)
    assert vectors.dtype == np.float32
    np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 1.0)
    assert components.model.image_batch_sizes == [2, 2, 1]


def test_embed_text_returns_normalised_vector(components):
    vector = embed_text("a person walking", components)

    assert vector.shape == (512,)
    assert vector.dtype == np.float32
    assert np.linalg.norm(vector) == pytest.approx(1.0)


def test_embed_images_rejects_empty_input(components):
    with pytest.raises(ValueError, match="At least one image"):
        embed_images([], components)


def test_embed_images_rejects_non_positive_batch_size(components):
    with pytest.raises(ValueError, match="batch_size"):
        embed_images(["unused.jpg"], components, batch_size=0)


def test_embed_images_rejects_missing_file(components, tmp_path):
    with pytest.raises(FileNotFoundError, match="Image not found"):
        embed_images([tmp_path / "missing.jpg"], components)


@pytest.mark.parametrize("query", ["", "   ", "\n"])
def test_embed_text_rejects_empty_query(components, query):
    with pytest.raises(ValueError, match="text must not be empty"):
        embed_text(query, components)

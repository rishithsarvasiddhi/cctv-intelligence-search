from types import SimpleNamespace

import pytest
import torch

from cctv_search.embeddings.openclip import load_model


class FakeModel:
    def __init__(self):
        self.device = None
        self.training = True

    def to(self, device):
        self.device = device
        return self

    def eval(self):
        self.training = False
        return self


@pytest.fixture
def fake_openclip(monkeypatch):
    model = FakeModel()
    calls = {}

    def create_model_and_transforms(model_name, pretrained):
        calls["model_name"] = model_name
        calls["pretrained"] = pretrained
        return model, object(), "image-preprocess"

    def get_tokenizer(model_name):
        calls["tokenizer_model_name"] = model_name
        return "text-tokenizer"

    monkeypatch.setattr(
        "cctv_search.embeddings.openclip.open_clip",
        SimpleNamespace(
            create_model_and_transforms=create_model_and_transforms,
            get_tokenizer=get_tokenizer,
        ),
    )
    return model, calls


def test_load_model_automatically_selects_cuda_when_available(
    monkeypatch, fake_openclip
):
    model, calls = fake_openclip
    monkeypatch.setattr(
        "cctv_search.embeddings.openclip.torch.cuda.is_available",
        lambda: True,
    )

    components = load_model()

    assert components.device == torch.device("cuda")
    assert model.device == torch.device("cuda")
    assert model.training is False
    assert components.preprocess == "image-preprocess"
    assert components.tokenizer == "text-tokenizer"
    assert calls["model_name"] == "ViT-B-32"
    assert calls["pretrained"] == "laion2b_s34b_b79k"


def test_load_model_falls_back_to_cpu(monkeypatch, fake_openclip):
    model, _ = fake_openclip
    monkeypatch.setattr(
        "cctv_search.embeddings.openclip.torch.cuda.is_available",
        lambda: False,
    )

    components = load_model()

    assert components.device == torch.device("cpu")
    assert model.device == torch.device("cpu")
    assert model.training is False


def test_load_model_accepts_explicit_cpu_device(fake_openclip):
    model, _ = fake_openclip

    components = load_model(device="cpu")

    assert components.device == torch.device("cpu")
    assert model.device == torch.device("cpu")


def test_load_model_rejects_cuda_when_unavailable(monkeypatch, fake_openclip):
    monkeypatch.setattr(
        "cctv_search.embeddings.openclip.torch.cuda.is_available",
        lambda: False,
    )

    with pytest.raises(RuntimeError, match="CUDA was requested"):
        load_model(device="cuda")

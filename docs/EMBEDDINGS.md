# Image and text embeddings

The `cctv_search.embeddings.generation` module uses a loaded OpenCLIP model
to map extracted frames and natural-language queries into a shared vector space.

```python
from pathlib import Path
from cctv_search.embeddings.openclip import load_model
from cctv_search.embeddings.generation import embed_images, embed_text

components = load_model()
image_vectors = embed_images(
    [Path("frames/frame_000001.jpg"), Path("frames/frame_000002.jpg")],
    components,
    batch_size=16,
)
query_vector = embed_text("a person carrying a backpack", components)
```

For ViT-B-32, vectors have 512 dimensions. Image vectors have shape (N, 512);
a text vector has shape (512,). Both are L2-normalised float32 NumPy arrays,
so their dot product is cosine similarity, not a probability.

Generate and persist image vectors during indexing. At query time, encode only
the text query and compare it with stored image vectors. The checkpoint is
downloaded and cached by OpenCLIP on first model load. Keep weights, footage,
frames, and embeddings out of Git.

These unit tests mock model inference and do not download weights or require a
GPU. Run a real-model smoke test separately on a machine with the checkpoint.

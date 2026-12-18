# Development plan

Target demo deadline: **29 December 2026**. This is a solo, $0-budget project, so keep the first release deliberately narrow.

## MVP pipeline

1. **Video ingestion:** validate supported video files and read duration, dimensions, and frame rate.
2. **Frame sampling:** sample at a configurable interval (initially around 1 frame/second); store source video ID and exact timestamp for every frame.
3. **Detection:** run a small YOLO model on sampled frames; persist class, confidence, and bounding boxes.
4. **Embeddings:** encode frames with an OpenCLIP image encoder. Encode each text query with the matching text encoder.
5. **Retrieval:** rank frame embeddings by cosine similarity and return source video + timestamp + preview frame.
6. **UI:** local Streamlit interface for upload, indexing progress, query input, and timestamped results.

## Scope boundaries

- CLIP-style image-text similarity is frame-level visual retrieval; it does not inherently understand motion, event order, or exact actions.
- ByteTrack can associate detections across frames, but tracking alone does not establish semantic intent.
- Temporal queries should be added only with explicit, tested logic over timestamps and tracks.
- Prefer transparent evidence (matched frame, timestamp, detected objects, similarity score) over unsupported natural-language explanations.

## Engineering constraints

- Target Python 3.11 on Windows.
- Target an NVIDIA GPU with 8 GB VRAM and 16 GB system RAM; benchmark batch sizes and use streaming/batched processing.
- Never load an entire video or all extracted frames into memory at once.
- Keep raw footage, extracted frames, model weights, embeddings, and SQLite databases out of Git.
- Use local inference and free/open-source components; do not add paid APIs or hosted dependencies.
- Add unit tests around timestamp conversion, frame sampling, similarity ranking, and storage as those modules are implemented.

## Suggested implementation order

- [ ] Environment and package scaffold
- [ ] Video metadata and frame sampling
- [ ] YOLO detection
- [ ] OpenCLIP image/text embeddings
- [ ] Similarity retrieval
- [ ] SQLite persistence and re-indexing
- [ ] Streamlit workflow
- [ ] Tracking / narrowly defined temporal filters
- [ ] End-to-end tests and demo rehearsal

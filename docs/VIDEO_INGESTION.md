# Video ingestion

The video module inspects local video files and extracts sampled frames. It
does not upload footage or send it to an external service.

    from cctv_search.video import extract_frames, inspect_video

    metadata = inspect_video("path/to/camera.mp4")
    print(metadata.duration_seconds, metadata.fps, metadata.width, metadata.height)

    frames = extract_frames(
        "path/to/camera.mp4",
        output_dir="data/frames/camera",
        sample_interval_seconds=1.0,
    )
    for frame in frames:
        print(frame.path, frame.timestamp_seconds, frame.timestamp_ms)

Frames are decoded sequentially and written immediately, keeping memory use
bounded by one decoded frame. Timestamps are derived from source frame index
and reported FPS. This is suitable for the initial constant-frame-rate MVP;
variable-frame-rate videos may need a timestamp-aware FFmpeg backend later.

OpenCV is included in the runtime requirements. Unsupported files, invalid
metadata, and videos with no decodable sampled frames raise
VideoIngestionError. A decode failure after some valid frames returns the
frames extracted so far.

Keep source footage and extracted frames in local data directories. These
paths and common video/database/model artifacts are excluded from Git.

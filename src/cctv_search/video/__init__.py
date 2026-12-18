"""Video ingestion and frame sampling."""

from cctv_search.video.ingest import (
    ExtractedFrame, VideoIngestionError, VideoMetadata, extract_frames,
    inspect_video,
)

__all__ = [
    "ExtractedFrame", "VideoIngestionError", "VideoMetadata",
    "extract_frames", "inspect_video",
]

"""Local video metadata inspection and timestamp-preserving frame extraction."""
from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path


class VideoIngestionError(ValueError):
    """Raised when a video cannot be inspected or decoded."""


@dataclass(frozen=True)
class VideoMetadata:
    """Basic properties reported by the video container/decoder."""
    path: Path
    fps: float
    frame_count: int
    width: int
    height: int
    duration_seconds: float


@dataclass(frozen=True)
class ExtractedFrame:
    """A sampled frame and its position in the original source video."""
    path: Path
    frame_index: int
    timestamp_seconds: float

    @property
    def timestamp_ms(self) -> int:
        return round(self.timestamp_seconds * 1000)


def _open_capture(path: str | Path):
    try:
        import cv2
    except ImportError as exc:  # pragma: no cover
        raise VideoIngestionError(
            "OpenCV is required for video ingestion. Install requirements.txt."
        ) from exc

    source = Path(path).expanduser()
    if not source.is_file():
        raise VideoIngestionError(f"Video file does not exist: {source}")

    capture = cv2.VideoCapture(str(source))
    if not capture.isOpened():
        capture.release()
        raise VideoIngestionError(f"Could not open video file: {source}")
    return cv2, source, capture


def inspect_video(path: str | Path) -> VideoMetadata:
    """Read video metadata without loading its frames into memory."""
    cv2, source, capture = _open_capture(path)
    try:
        fps = float(capture.get(cv2.CAP_PROP_FPS))
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if (not math.isfinite(fps) or fps <= 0 or frame_count <= 0
                or width <= 0 or height <= 0):
            raise VideoIngestionError(
                f"Video metadata is invalid or unsupported: {source}"
            )
        return VideoMetadata(
            path=source, fps=fps, frame_count=frame_count, width=width,
            height=height, duration_seconds=frame_count / fps,
        )
    finally:
        capture.release()


def extract_frames(
    path: str | Path,
    output_dir: str | Path,
    sample_interval_seconds: float = 1.0,
) -> list[ExtractedFrame]:
    """Decode sequentially and save sampled frames with original timestamps."""
    if not math.isfinite(sample_interval_seconds) or sample_interval_seconds <= 0:
        raise ValueError("sample_interval_seconds must be a positive finite number")

    cv2, source, capture = _open_capture(path)
    destination = Path(output_dir).expanduser()
    destination.mkdir(parents=True, exist_ok=True)
    extracted: list[ExtractedFrame] = []

    try:
        fps = float(capture.get(cv2.CAP_PROP_FPS))
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if not math.isfinite(fps) or fps <= 0 or frame_count <= 0:
            raise VideoIngestionError(
                f"Video metadata is invalid or unsupported: {source}"
            )

        step = max(1, round(sample_interval_seconds * fps))
        next_sample = 0
        frame_index = 0
        while frame_index < frame_count:
            ok, frame = capture.read()
            if not ok:
                break
            if frame_index == next_sample:
                frame_path = destination / f"frame_{frame_index:09d}.jpg"
                if not cv2.imwrite(str(frame_path), frame):
                    raise VideoIngestionError(
                        f"Could not write extracted frame: {frame_path}"
                    )
                extracted.append(ExtractedFrame(
                    path=frame_path,
                    frame_index=frame_index,
                    timestamp_seconds=frame_index / fps,
                ))
                next_sample += step
            frame_index += 1

        if not extracted:
            raise VideoIngestionError(f"No frames could be decoded from: {source}")
        return extracted
    finally:
        capture.release()

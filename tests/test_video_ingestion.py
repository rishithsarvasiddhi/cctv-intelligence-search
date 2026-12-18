from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

from cctv_search.video.ingest import (
    VideoIngestionError, extract_frames, inspect_video,
)


class FakeCapture:
    def __init__(self, *, opened=True, fps=2.0, frame_count=5, width=64, height=48):
        self.opened = opened
        self.properties = {1: fps, 2: frame_count, 3: width, 4: height}
        self.position = 0
        self.released = False

    def isOpened(self):
        return self.opened

    def get(self, prop):
        return self.properties[prop]

    def read(self):
        if self.position >= self.properties[2]:
            return False, None
        frame = f"frame-{self.position}"
        self.position += 1
        return True, frame

    def release(self):
        self.released = True


@pytest.fixture
def fake_cv2(monkeypatch, tmp_path):
    video = tmp_path / "sample.mp4"
    video.write_bytes(b"not a real video")
    captures = []
    written = []

    def video_capture(_path):
        capture = FakeCapture()
        captures.append(capture)
        return capture

    def imwrite(path, frame):
        Path(path).write_text(frame, encoding="utf-8")
        written.append((Path(path), frame))
        return True

    module = SimpleNamespace(
        VideoCapture=video_capture, CAP_PROP_FPS=1, CAP_PROP_FRAME_COUNT=2,
        CAP_PROP_FRAME_WIDTH=3, CAP_PROP_FRAME_HEIGHT=4, imwrite=imwrite,
    )
    monkeypatch.setitem(sys.modules, "cv2", module)
    return video, captures, written


def test_inspect_video_returns_metadata_and_releases_capture(fake_cv2):
    video, captures, _ = fake_cv2
    metadata = inspect_video(video)
    assert metadata.path == video
    assert metadata.fps == 2.0
    assert metadata.frame_count == 5
    assert (metadata.width, metadata.height) == (64, 48)
    assert metadata.duration_seconds == 2.5
    assert captures[0].released


def test_extract_frames_samples_at_interval_and_preserves_timestamps(fake_cv2, tmp_path):
    video, captures, written = fake_cv2
    frames = extract_frames(video, tmp_path / "frames", sample_interval_seconds=1.0)
    assert [frame.frame_index for frame in frames] == [0, 2, 4]
    assert [frame.timestamp_seconds for frame in frames] == [0.0, 1.0, 2.0]
    assert [frame.timestamp_ms for frame in frames] == [0, 1000, 2000]
    assert len(written) == 3
    assert all(frame.path.is_file() for frame in frames)
    assert captures[0].released


@pytest.mark.parametrize("interval", [0, -1, float("inf"), float("nan")])
def test_extract_frames_rejects_invalid_sampling_interval(fake_cv2, tmp_path, interval):
    video, _, _ = fake_cv2
    with pytest.raises(ValueError, match="positive finite"):
        extract_frames(video, tmp_path / "frames", interval)


def test_inspect_video_rejects_missing_file(tmp_path):
    with pytest.raises(VideoIngestionError, match="does not exist"):
        inspect_video(tmp_path / "missing.mp4")


def test_inspect_video_rejects_invalid_metadata(fake_cv2, monkeypatch):
    video, _, _ = fake_cv2
    import cv2
    capture = FakeCapture(fps=0)
    monkeypatch.setattr(cv2, "VideoCapture", lambda _path: capture)
    with pytest.raises(VideoIngestionError, match="metadata"):
        inspect_video(video)
    assert capture.released


def test_extract_frames_rejects_video_with_no_decodable_frames(fake_cv2, monkeypatch, tmp_path):
    video, _, _ = fake_cv2
    import cv2

    class EmptyCapture(FakeCapture):
        def read(self):
            return False, None

    capture = EmptyCapture()
    monkeypatch.setattr(cv2, "VideoCapture", lambda _path: capture)
    with pytest.raises(VideoIngestionError, match="No frames"):
        extract_frames(video, tmp_path / "frames")
    assert capture.released

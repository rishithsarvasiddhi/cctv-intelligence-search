# Sliding temporal windows

The temporal package groups timestamped observations into overlapping time
intervals. It has no dependency on YOLO, ByteTrack, OpenCV, or a GPU.

## Usage

Observations must be ordered by non-decreasing timestamp and expose a
`timestamp_seconds` attribute or mapping key:

```python
from dataclasses import dataclass
from cctv_search.temporal import iter_sliding_windows

@dataclass
class Observation:
    timestamp_seconds: float
    track_id: int

items = [Observation(0.5, 7), Observation(1.5, 7), Observation(4.0, 9)]
for window in iter_sliding_windows(items, window_seconds=5, overlap_seconds=2):
    print(window.start_seconds, window.end_seconds, window.observations)
```

A five-second window with two seconds of overlap advances by three seconds.
Intervals are half-open: `[start_seconds, end_seconds)`. Empty windows are
omitted, and a final partial window is emitted when it contains observations.
The iterator consumes observations incrementally and retains only observations
needed by the active overlapping windows. Input must be sorted by timestamp.

For custom observation types, pass
`timestamp_getter=lambda item: item["time"]`.

## Integration

The intended input is the shared tracking-observation contract, with a
`timestamp_seconds` field. This module deliberately does not import the
detection/tracking package, allowing it to be developed independently while
YOLO + ByteTrack integration is in progress.

Windowing groups observations by time; it does not infer actions or prove
object interactions. Motion and event logic will be implemented separately.

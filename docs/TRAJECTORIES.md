# Trajectory Models

The temporal package represents the path of a tracked object as a sequence of
timestamped observations. The tracker supplies observations; this module groups
them without attempting to infer motion or high-level actions.

## Observation contract

The grouping helpers expect each observation to expose the fields from the
shared tracking contract:

- `frame_index`
- `timestamp_seconds`
- `track_id`
- `class_name`
- `confidence`
- `bbox`, as `(x1, y1, x2, y2)` pixel coordinates

The contract is consumed structurally, so the temporal module does not need to
import the detector implementation. This keeps the two workstreams independently
developable.

## Building trajectories

Camera identity is passed separately because the shared observation contract is
camera-agnostic.

```python
from cctv_search.temporal.trajectory import build_trajectories

trajectories = build_trajectories(
    observations=track_observations,
    camera_id="warehouse-camera-1",
)

for trajectory in trajectories:
    print(
        trajectory.track_id,
        trajectory.class_name,
        trajectory.start_seconds,
        trajectory.end_seconds,
    )
```

Observations may be interleaved between tracks. The helper groups by track ID,
sorts each group by timestamp, and returns trajectories in ascending track-ID
order. A track ID must retain a consistent class name within one call. Empty
input returns an empty tuple.

## Bounding-box centre

`bbox_center((x1, y1, x2, y2))` returns the pixel-coordinate centre of a
bounding box. This is a useful basic position estimate for later trajectory and
motion calculations. It validates coordinate count, finiteness, and box
orientation.

Image coordinates normally increase to the right on the x-axis and downwards
on the y-axis. The returned centre is in pixels, not metres; physical speed
requires camera calibration.

## Scope and limitations

- A trajectory is only as reliable as the tracker IDs. Track fragmentation,
  ID switches, occlusion, and missed detections can split or corrupt paths.
- This module does not calculate speed, direction, distance to a region, or
  events. Those belong in the motion and event-analysis layers.
- Track IDs are grouped within the supplied camera input. Do not combine
  observations from separate cameras in one call unless their track-ID
  namespaces are known to be shared.
- Camera-specific region geometry is defined separately in `regions.py`.

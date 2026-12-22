# Motion Analysis

The motion layer converts a tracked object's bounding-box observations into basic pixel-space movement statistics. It is separate from YOLO and ByteTrack: the tracker supplies boxes and timestamps; this module measures how those boxes move.

## Usage

```python
from cctv_search.temporal.motion import analyse_trajectory
from cctv_search.temporal.trajectory import build_trajectories

trajectories = build_trajectories(track_observations, camera_id="entrance-cam")
for trajectory in trajectories:
    motion = analyse_trajectory(trajectory, min_movement_pixels=5.0)
    print(trajectory.track_id, motion.direction, motion.average_speed_pixels_per_second, motion.is_moving)
```

## Measurements

- `start_center` and `end_center`: first and last bounding-box centres, in pixels.
- `dx` and `dy`: net horizontal and vertical displacement in pixels.
- `net_displacement_pixels`: straight-line distance between first and last centres.
- `path_length_pixels`: sum of distances between consecutive centres. This captures movement that returns near its starting point.
- `average_speed_pixels_per_second`: path length divided by elapsed time.
- `net_speed_pixels_per_second`: net displacement divided by elapsed time.
- `direction`: `left`, `right`, `up`, `down`, a diagonal such as `down-right`, `no_net_direction`, or `stationary`.
- `horizontal_direction` and `vertical_direction`: axis-level direction, or `None` when that axis has no meaningful net displacement.
- `is_moving`: whether total path length is greater than `min_movement_pixels` (default 5 pixels).

Image coordinates normally increase rightwards on x and downwards on y. Negative `dx` means left and negative `dy` means up.

## Threshold and interpretation

The default 5-pixel threshold is a starting point, not a universal CCTV calibration. Bounding-box jitter depends on resolution, camera angle, object distance, detector quality, and sampling rate. Tune it on representative footage. The threshold is applied to total path length for the moving/stationary decision and to net axis displacement for direction labels.

A path can be classified as moving while having `no_net_direction` if it moves and returns close to its starting point. This is intentional: path length and net displacement answer different questions.

## Limitations

- Speeds are pixels per second, not metres per second. Physical speed requires camera calibration and a mapping from image coordinates to the scene.
- Direction is the net start-to-end direction, not a detailed account of every turn. Use sliding windows or shorter trajectory segments for local direction.
- This module does not identify doors, infer intent, or classify actions. Region-relative events such as approaching a door belong in a later event-analysis layer.
- Results inherit ByteTrack limitations, including missed detections, track fragmentation, and ID switches.
- A trajectory with no positive elapsed time reports zero speed to avoid division by zero; review such data if it occurs in real footage.

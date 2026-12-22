# Camera-specific spatial regions

This document describes how the temporal package represents fixed CCTV cameras
and named areas in each camera's field of view. The region model is independent
of YOLO, ByteTrack, OpenCV, and GPU inference.

## Design

A **Camera** represents a physical CCTV camera. Its identifier is used to
associate recordings and spatial regions with the same camera. The frame width
and height describe the reference image dimensions used when the region layout
was created.

A **Region** belongs to one camera and describes a named polygon in that
camera's image. A camera can have any number of regions, including multiple
regions of the same type (for example, a main door and a side door).

Supported region types are:

- `door`
- `entrance`
- `exit`
- `restricted`
- `custom`

## Coordinate system

Polygon coordinates are normalized to the range `[0.0, 1.0]`:

- `(0.0, 0.0)` is the top-left of the reference frame.
- `(1.0, 1.0)` is the bottom-right.
- `(0.5, 0.5)` is the frame centre.

This makes a region independent of pixel resolution when the recording has the
same camera view and aspect ratio. If the camera is moved, rotated, zoomed, or
the image is cropped, its region configuration may need to be recreated or
versioned. Normalization alone does not compensate for a changed camera view.

Vertices should be supplied around the polygon boundary in order. Do not repeat
the first vertex at the end; the closing edge is implicit.

## Data models

`Camera` fields:

| Field | Meaning |
| --- | --- |
| `camera_id` | Non-empty stable identifier for the physical camera |
| `name` | Non-empty display name |
| `frame_width` | Positive integer reference width in pixels |
| `frame_height` | Positive integer reference height in pixels |

`Region` fields:

| Field | Meaning |
| --- | --- |
| `region_id` | Non-empty identifier unique within the camera configuration |
| `camera_id` | Identifier of the camera this region belongs to |
| `name` | Non-empty display name, such as `Main Door` |
| `region_type` | One of the supported types above |
| `polygon` | At least three normalized `(x, y)` vertices |

Both models are immutable dataclasses. A region converts its input polygon to
tuples so later changes to the caller's original list cannot alter the saved
geometry.

## Validation

The models validate their own fields:

- Camera IDs and names must be non-empty strings.
- Frame dimensions must be positive integers (booleans are not accepted).
- Region IDs, camera IDs, and names must be non-empty strings.
- Region types must be supported values.
- A polygon must contain at least three distinct vertices.
- Each vertex must contain exactly two finite numeric coordinates in
  `[0.0, 1.0]`.
- A polygon must have non-zero area and must not self-intersect.

The model does not enforce camera/region registry membership or uniqueness
across a database; those responsibilities belong to the future storage layer.
The caller must ensure that a region's `camera_id` refers to the intended
camera and that region IDs are unique within that camera's configuration.

## Example

```python
from cctv_search.temporal import Camera, Region

camera = Camera(
    camera_id="cam-001",
    name="Main Hall Camera",
    frame_width=1920,
    frame_height=1080,
)

main_door = Region(
    region_id="door-main",
    camera_id=camera.camera_id,
    name="Main Door",
    region_type="door",
    polygon=[
        (0.70, 0.10),
        (0.95, 0.10),
        (0.95, 0.50),
        (0.70, 0.50),
    ],
)
```

The same camera can have additional regions, such as another door, an
entrance, an exit, and one or more restricted areas.

## Planned integration

A later UI can let a user draw polygons on a representative camera frame.
The resulting normalized coordinates can be stored with the camera
configuration and reused for recordings from that camera.

Trajectory and event modules can then compare tracked object positions with
these regions to evaluate events such as approaching a door, entering a region,
or crossing a restricted boundary. The region model itself does not infer
movement or user intent.

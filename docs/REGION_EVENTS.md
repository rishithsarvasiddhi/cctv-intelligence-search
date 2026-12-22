# Region-relative event detection

The event layer combines three existing inputs:

1. A Trajectory groups tracked observations for one object and camera.
2. A Camera provides the reference frame dimensions.
3. One or more Region polygons define named areas in that camera's view.

It detects geometric transitions and a simple approach trend. It does not infer intent, recognize activities, or determine why an object is moving.

## Usage

    from cctv_search.temporal import (
        Camera, Region, build_trajectories, detect_region_events,
    )

    camera = Camera(
        camera_id="front-entrance",
        name="Front entrance camera",
        frame_width=1920,
        frame_height=1080,
    )
    door = Region(
        region_id="main-door",
        camera_id=camera.camera_id,
        name="Main door",
        region_type="door",
        polygon=((0.70, 0.10), (0.95, 0.10), (0.95, 0.50), (0.70, 0.50)),
    )

    trajectories = build_trajectories(track_observations, camera_id=camera.camera_id)
    for trajectory in trajectories:
        events = detect_region_events(trajectory, camera, [door])
        for event in events:
            print(event.event_type, event.region_name, event.timestamp_seconds)

Each observation must provide timestamp_seconds, track_id, class_name, and pixel-coordinate bbox=(x1, y1, x2, y2).

## Supported events

- entered: the bounding-box centre changes from outside a region to inside it. The event timestamp is the first observation classified as inside.
- exited: the centre changes from inside to outside. The event timestamp is the first observation classified as outside.
- approaching: the trajectory starts and ends outside a region, and the distance from its centre to the region polygon decreases by at least min_approach_distance_pixels (default 20 pixels). The event is timestamped at the final observation and includes before/after distances.

A point exactly on a polygon boundary is treated as inside. Region polygons are stored in normalized coordinates and scaled using the supplied camera reference width and height before geometry calculations. Distances are measured in image pixels.

## Event data

RegionEvent is an immutable record containing event type, camera and track identity, object class, region identity/name/type, event timestamp, and optional before/after distances for approach events.

The function returns a tuple sorted by timestamp, then region ID and event type. It can evaluate multiple regions of the same camera independently.

## Interpretation and limitations

- Position is represented by the bounding-box centre. Large boxes, partial occlusion, or detector jitter can move this point even when the object's physical position changes little.
- Entry and exit are based on consecutive sampled observations. A fast object may cross a narrow region between samples without its centre ever being observed inside. Increase tracking sample rate for such scenes.
- Approach is a net start-to-end distance-reduction heuristic. A complex path can move away and later return closer; this basic detector does not establish sustained intent or a smooth approach. Use shorter sliding windows and validate thresholds against representative footage.
- Distances are pixels in the camera image, not physical distances.
- Events inherit tracker limitations such as missed detections, fragmented tracks, and ID switches.
- The caller must provide regions belonging to the same camera as the trajectory. Camera mismatches are rejected.
- A region event is a geometric observation, not proof of suspicious behaviour or any particular action.

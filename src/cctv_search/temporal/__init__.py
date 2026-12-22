"""Temporal and spatial utilities for timestamped video observations."""

from .motion import MotionSummary, analyse_trajectory
from .regions import Camera, Region
from .trajectory import Trajectory, bbox_center, build_trajectories
from .windows import TemporalWindow, iter_sliding_windows

__all__ = [
    "Camera",
    "MotionSummary",
    "Region",
    "TemporalWindow",
    "Trajectory",
    "analyse_trajectory",
    "bbox_center",
    "build_trajectories",
    "iter_sliding_windows",
]

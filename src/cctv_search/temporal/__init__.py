"""Temporal and spatial utilities for timestamped video observations."""

from .regions import Camera, Region
from .windows import TemporalWindow, iter_sliding_windows

__all__ = ["Camera", "Region", "TemporalWindow", "iter_sliding_windows"]

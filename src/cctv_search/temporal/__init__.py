"""Temporal utilities for timestamped video observations."""

from .windows import TemporalWindow, iter_sliding_windows

__all__ = ["TemporalWindow", "iter_sliding_windows"]

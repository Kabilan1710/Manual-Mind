from __future__ import annotations

import time
from contextlib import contextmanager
from collections.abc import Iterator
from dataclasses import dataclass


@dataclass
class Timer:
    duration_ms: float = 0.0


@contextmanager
def measure_time() -> Iterator[Timer]:
    timer = Timer()
    started = time.perf_counter()
    try:
        yield timer
    finally:
        timer.duration_ms = round((time.perf_counter() - started) * 1000, 2)


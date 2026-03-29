"""
Stream Service — background thread that generates live data points.
The UI reads from shared state without blocking.

Usage:
    from services.stream_service import StreamService
    StreamService.start()
    data = StreamService.get_data(window=60)
    StreamService.stop()
"""
import threading
import time
import random
import numpy as np
from typing import Optional


class _State:
    """Thread-safe shared state."""
    def __init__(self):
        self._lock = threading.Lock()
        self.running = False
        self._t: list[int] = []
        self._v1: list[float] = []
        self._v2: list[float] = []
        self._v3: list[float] = []
        self._open: list[float] = []
        self._high: list[float] = []
        self._low: list[float] = []
        self._close: list[float] = []
        self._tick = 0

    def push(self, tick, v1, v2, v3, o, h, l, c):
        with self._lock:
            self._t.append(tick)
            self._v1.append(v1)
            self._v2.append(v2)
            self._v3.append(v3)
            self._open.append(o)
            self._high.append(h)
            self._low.append(l)
            self._close.append(c)
            # Keep last 500 points max
            if len(self._t) > 500:
                for lst in (self._t, self._v1, self._v2, self._v3,
                            self._open, self._high, self._low, self._close):
                    del lst[0]

    def snapshot(self, window: int = 60) -> dict:
        with self._lock:
            n = min(window, len(self._t))
            return {
                "t":     list(self._t[-n:]),
                "v1":    list(self._v1[-n:]),
                "v2":    list(self._v2[-n:]),
                "v3":    list(self._v3[-n:]),
                "open":  list(self._open[-n:]),
                "high":  list(self._high[-n:]),
                "low":   list(self._low[-n:]),
                "close": list(self._close[-n:]),
            }

    def seed(self, n: int = 60):
        """Pre-fill with n historical points so UI has data immediately."""
        np.random.seed(42)
        v1 = list(np.random.normal(100, 15, n))
        v2 = list(np.random.normal(80, 12, n))
        v3 = list(np.random.normal(60, 10, n))
        closes = list(np.random.normal(100, 10, n))
        for i in range(n):
            o = closes[i - 1] if i > 0 else closes[0]
            c = closes[i]
            h = max(o, c) + abs(random.gauss(0, 3))
            l = min(o, c) - abs(random.gauss(0, 3))
            self.push(i, v1[i], v2[i], v3[i], o, h, l, c)
        self._tick = n


_state = _State()
_thread: Optional[threading.Thread] = None


def _worker(interval: float):
    _state.seed()
    while _state.running:
        time.sleep(interval)
        if not _state.running:
            break
        last_close = _state._close[-1] if _state._close else 100.0
        o = last_close
        c = last_close + random.gauss(0, 5)
        h = max(o, c) + abs(random.gauss(0, 3))
        l = min(o, c) - abs(random.gauss(0, 3))
        v1 = (_state._v1[-1] if _state._v1 else 100.0) + random.gauss(0, 8)
        v2 = (_state._v2[-1] if _state._v2 else 80.0) + random.gauss(0, 6)
        v3 = (_state._v3[-1] if _state._v3 else 60.0) + random.gauss(0, 5)
        _state._tick += 1
        _state.push(_state._tick, v1, v2, v3, o, h, l, c)


class StreamService:

    @staticmethod
    def start(interval: float = 1.0):
        """Start background data generator. Safe to call multiple times."""
        global _thread
        if _state.running:
            return
        _state.running = True
        _thread = threading.Thread(target=_worker, args=(interval,), daemon=True)
        _thread.start()

    @staticmethod
    def stop():
        global _thread
        _state.running = False
        if _thread:
            _thread.join(timeout=2)
            _thread = None

    @staticmethod
    def is_running() -> bool:
        return _state.running

    @staticmethod
    def get_data(window: int = 60) -> dict:
        """Get latest window of data points. Non-blocking."""
        return _state.snapshot(window)

    @staticmethod
    def seed_if_empty(n: int = 60):
        """Ensure there's data even before start() is called."""
        if not _state._t:
            _state.seed(n)

"""AutoClicker core: background worker thread executing click callbacks at a given interval.

Decoupled from GUI and pynput dependencies for straightforward unit testing.
"""
from __future__ import annotations

import random
import threading
from typing import Callable, Optional

MIN_INTERVAL = 0.01  # seconds (10 ms) - lower bound to prevent system overload


class ClickWorker:
    """Executes clicks in a separate thread until stopped or the click limit is reached."""

    def __init__(
        self,
        click_fn: Callable[[], None],
        interval: float = 0.1,
        jitter: float = 0.0,
        max_clicks: int = 0,
        on_finish: Optional[Callable[[], None]] = None,
    ) -> None:
        """
        :param click_fn: callback performing a single click
        :param interval: delay between clicks in seconds
        :param jitter: random interval variance, 0.0-1.0 (0.2 = ±20%)
        :param max_clicks: total number of clicks to perform; 0 = infinite
        :param on_finish: callback triggered when the thread finishes naturally (limit reached)
        """
        if interval < MIN_INTERVAL:
            raise ValueError(f"Interval cannot be less than {MIN_INTERVAL} s")
        if not 0.0 <= jitter <= 1.0:
            raise ValueError("jitter must be within the range 0.0-1.0")
        if max_clicks < 0:
            raise ValueError("max_clicks cannot be negative")

        self._click_fn = click_fn
        self._interval = interval
        self._jitter = jitter
        self._max_clicks = max_clicks
        self._on_finish = on_finish

        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._clicks = 0

    @property
    def clicks(self) -> int:
        return self._clicks

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def _next_delay(self) -> float:
        if self._jitter == 0:
            return self._interval
        delta = self._interval * self._jitter
        return max(MIN_INTERVAL, random.uniform(self._interval - delta, self._interval + delta))

    def _run(self) -> None:
        while not self._stop_event.is_set():
            if self._max_clicks and self._clicks >= self._max_clicks:
                break
            self._click_fn()
            self._clicks += 1
            # Use wait() instead of sleep() so stop triggers immediately
            if self._stop_event.wait(self._next_delay()):
                break
        finished_naturally = not self._stop_event.is_set()
        if finished_naturally and self._on_finish:
            self._on_finish()

    def start(self) -> None:
        if self.is_running:
            return
        self._stop_event.clear()
        self._clicks = 0
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None and self._thread is not threading.current_thread():
            self._thread.join(timeout=1)
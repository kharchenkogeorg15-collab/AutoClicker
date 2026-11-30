import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from clicker_core import ClickWorker  # noqa: E402


def test_stops_after_max_clicks():
    calls = []
    done = []
    w = ClickWorker(lambda: calls.append(1), interval=0.01, max_clicks=5,
                    on_finish=lambda: done.append(True))
    w.start()
    time.sleep(0.3)
    assert len(calls) == 5
    assert w.clicks == 5
    assert done == [True]
    assert not w.is_running


def test_manual_stop():
    calls = []
    w = ClickWorker(lambda: calls.append(1), interval=0.01)
    w.start()
    time.sleep(0.1)
    w.stop()
    count = len(calls)
    time.sleep(0.1)
    assert count > 0
    assert len(calls) == count
    assert not w.is_running


def test_jitter_stays_in_bounds():
    w = ClickWorker(lambda: None, interval=0.1, jitter=0.2)
    for _ in range(200):
        assert 0.08 - 1e-9 <= w._next_delay() <= 0.12 + 1e-9


@pytest.mark.parametrize("kwargs", [
    {"interval": 0.001},
    {"interval": 0.1, "jitter": 1.5},
    {"interval": 0.1, "max_clicks": -1},
])
def test_invalid_arguments(kwargs):
    with pytest.raises(ValueError):
        ClickWorker(lambda: None, **kwargs)

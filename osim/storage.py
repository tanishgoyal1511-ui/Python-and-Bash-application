"""Disk-scheduling algorithms. Head movement is the sum of |cylinder differences|.
SCAN/C-SCAN travel to the physical disk ends; LOOK/C-LOOK only to the last request.
For C-SCAN / C-LOOK the return jump is counted as movement (textbook convention)."""
from dataclasses import dataclass

from .logger import get_logger
from .validation import InputError, to_int

log = get_logger("storage")


@dataclass
class DiskResult:
    algorithm: str
    path: list            # cylinders visited in order (includes turn-around points)
    total_movement: int
    requests: int

    @property
    def avg_seek(self):
        return self.total_movement / self.requests


def check_disk(requests, head, size):
    size = to_int(size, "disk size", 2, 1_000_000)
    head = to_int(head, "head position", 0, size - 1)
    if not requests:
        raise InputError("At least one request is required")
    if len(requests) > 2000:
        raise InputError("At most 2000 requests are supported")
    reqs = [to_int(r, "cylinder request", 0, size - 1) for r in requests]
    return reqs, head, size


def _movement(head, path):
    pos, total = head, 0
    for c in path:
        total += abs(c - pos)
        pos = c
    return total


def _make(name, head, path, n):
    return DiskResult(name, path, _movement(head, path), n)


def fcfs(reqs, head, size):
    return _make("FCFS", head, list(reqs), len(reqs))


def sstf(reqs, head, size):
    pending, pos, path = list(reqs), head, []
    while pending:
        nxt = min(pending, key=lambda c: (abs(c - pos), c))
        pending.remove(nxt)
        path.append(nxt)
        pos = nxt
    return _make("SSTF", head, path, len(reqs))


def _split(reqs, head):
    return sorted(r for r in reqs if r < head), sorted(r for r in reqs if r >= head)


def scan(reqs, head, size, direction="up"):
    lo, hi = _split(reqs, head)
    path = hi + [size - 1] + lo[::-1] if direction == "up" else lo[::-1] + [0] + hi
    return _make("SCAN", head, path, len(reqs))


def cscan(reqs, head, size, direction="up"):
    lo, hi = _split(reqs, head)
    path = hi + [size - 1, 0] + lo if direction == "up" else lo[::-1] + [0, size - 1] + hi[::-1]
    return _make("C-SCAN", head, path, len(reqs))


def look(reqs, head, size, direction="up"):
    lo, hi = _split(reqs, head)
    path = hi + lo[::-1] if direction == "up" else lo[::-1] + hi
    return _make("LOOK", head, path, len(reqs))


def clook(reqs, head, size, direction="up"):
    lo, hi = _split(reqs, head)
    path = hi + lo if direction == "up" else lo[::-1] + hi[::-1]
    return _make("C-LOOK", head, path, len(reqs))


def compare_disk(requests, head, size, direction="up"):
    if direction not in ("up", "down"):
        raise InputError("Direction must be 'up' or 'down'")
    reqs, head, size = check_disk(requests, head, size)
    log.info("disk scheduling: %d requests head=%d size=%d dir=%s", len(reqs), head, size, direction)
    return [fcfs(reqs, head, size), sstf(reqs, head, size),
            scan(reqs, head, size, direction), cscan(reqs, head, size, direction),
            look(reqs, head, size, direction), clook(reqs, head, size, direction)]

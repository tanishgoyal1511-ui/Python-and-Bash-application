"""Memory management: page replacement (FIFO, LRU, Optimal, Clock) and
fixed-partition contiguous allocation (First / Best / Worst fit)."""
from dataclasses import dataclass

from .logger import get_logger
from .validation import InputError, to_int

log = get_logger("memory")
MAX_REFS = 5_000
MAX_FRAMES = 1_000


def check_refs(refs, frames):
    if not refs:
        raise InputError("Reference string must not be empty")
    if len(refs) > MAX_REFS:
        raise InputError(f"Reference string may have at most {MAX_REFS} entries")
    for r in refs:
        to_int(r, "page number", 0, 1_000_000)
    return to_int(frames, "frame count", 1, MAX_FRAMES)


@dataclass
class PageResult:
    algorithm: str
    frames: int
    faults: int
    hits: int
    steps: list          # [(page, frames_snapshot, was_fault, victim_or_None)]

    @property
    def fault_rate(self):
        total = self.faults + self.hits
        return self.faults / total if total else 0.0


def _result(name, k, steps):
    faults = sum(1 for s in steps if s[2])
    return PageResult(name, k, faults, len(steps) - faults, steps)


def _snap(frames, k):
    return tuple(frames) + (None,) * (k - len(frames))


def fifo(refs, k):
    k = check_refs(refs, k)
    frames, nxt, steps = [], 0, []
    for pg in refs:
        if pg in frames:
            steps.append((pg, _snap(frames, k), False, None))
        elif len(frames) < k:
            frames.append(pg)
            steps.append((pg, _snap(frames, k), True, None))
        else:
            victim = frames[nxt]
            frames[nxt] = pg
            nxt = (nxt + 1) % k
            steps.append((pg, _snap(frames, k), True, victim))
    return _result("FIFO", k, steps)


def lru(refs, k):
    k = check_refs(refs, k)
    frames, steps = [], []          # frames kept in recency order (oldest first)
    for pg in refs:
        if pg in frames:
            frames.remove(pg)
            frames.append(pg)
            steps.append((pg, _snap(frames, k), False, None))
        else:
            victim = frames.pop(0) if len(frames) == k else None
            frames.append(pg)
            steps.append((pg, _snap(frames, k), True, victim))
    return _result("LRU", k, steps)


def optimal(refs, k):
    k = check_refs(refs, k)
    frames, steps = [], []

    def next_use(page, start):
        try:
            return refs.index(page, start)
        except ValueError:
            return float("inf")

    for i, pg in enumerate(refs):
        if pg in frames:
            steps.append((pg, _snap(frames, k), False, None))
        elif len(frames) < k:
            frames.append(pg)
            steps.append((pg, _snap(frames, k), True, None))
        else:
            victim = max(frames, key=lambda f: next_use(f, i + 1))
            frames[frames.index(victim)] = pg
            steps.append((pg, _snap(frames, k), True, victim))
    return _result("Optimal", k, steps)


def clock(refs, k):
    """Second-chance (clock) approximation of LRU."""
    k = check_refs(refs, k)
    frames, ref_bit, hand, steps = [None] * k, [0] * k, 0, []
    for pg in refs:
        if pg in frames:
            ref_bit[frames.index(pg)] = 1
            steps.append((pg, tuple(frames), False, None))
            continue
        victim = None
        while True:
            if frames[hand] is None or ref_bit[hand] == 0:
                victim = frames[hand]
                frames[hand], ref_bit[hand] = pg, 1
                hand = (hand + 1) % k
                break
            ref_bit[hand] = 0
            hand = (hand + 1) % k
        steps.append((pg, tuple(frames), True, victim))
    return _result("Clock", k, steps)


PAGE_ALGORITHMS = {"FIFO": fifo, "LRU": lru, "Optimal": optimal, "Clock": clock}


def compare_page_algorithms(refs, k):
    log.info("page replacement: %d refs, %s frames", len(refs), k)
    return [fn(refs, k) for fn in PAGE_ALGORITHMS.values()]


def fault_curve(refs, max_frames):
    """Faults per algorithm for frame counts 1..max_frames (used for charts / Belady)."""
    return {name: [fn(refs, k).faults for k in range(1, max_frames + 1)]
            for name, fn in PAGE_ALGORITHMS.items()}


def detect_belady(refs, max_frames=10):
    """Return [(frames_small, frames_large, faults_small, faults_large)] where FIFO got worse."""
    curve = fault_curve(refs, max_frames)["FIFO"]
    return [(k, k + 1, curve[k - 1], curve[k]) for k in range(1, max_frames)
            if curve[k] > curve[k - 1]]


# ---------------- contiguous (fixed-partition) allocation ----------------
@dataclass
class AllocResult:
    strategy: str
    assignment: dict          # request name -> partition index or None
    internal_frag: int
    external_frag: int
    utilization: float
    unallocated: list


def allocate(partitions, requests, strategy):
    """requests: [(name, size)]. Each partition holds at most one process."""
    if not partitions:
        raise InputError("At least one partition is required")
    if not requests:
        raise InputError("At least one memory request is required")
    sizes = [to_int(p, "partition size", 1, 10**9) for p in partitions]
    strategy = strategy.lower()
    if strategy not in ("first", "best", "worst"):
        raise InputError("Strategy must be first, best or worst")
    used = [False] * len(sizes)
    assignment, internal, placed = {}, 0, 0
    for name, size in requests:
        size = to_int(size, f"{name} size", 1, 10**9)
        cands = [j for j in range(len(sizes)) if not used[j] and sizes[j] >= size]
        if not cands:
            assignment[name] = None
            continue
        j = {"first": cands[0],
             "best": min(cands, key=lambda c: sizes[c]),
             "worst": max(cands, key=lambda c: sizes[c])}[strategy]
        used[j] = True
        assignment[name] = j
        internal += sizes[j] - size
        placed += size
    unalloc = [n for n, j in assignment.items() if j is None]
    external = sum(s for s, u in zip(sizes, used) if not u) if unalloc else 0
    return AllocResult(strategy.capitalize() + " fit", assignment, internal, external,
                       100.0 * placed / sum(sizes), unalloc)


def compare_fits(partitions, requests):
    log.info("contiguous allocation: %d partitions, %d requests", len(partitions), len(requests))
    return [allocate(partitions, requests, s) for s in ("first", "best", "worst")]

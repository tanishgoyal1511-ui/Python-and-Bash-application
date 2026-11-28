"""Deadlock handling: Banker's algorithm (avoidance) and detection."""
from .logger import get_logger
from .validation import InputError, to_int

log = get_logger("deadlock")
MAX_PROC, MAX_RES = 50, 20


def _matrix(m, name, cols=None):
    if not m or not isinstance(m, (list, tuple)):
        raise InputError(f"{name} matrix must not be empty")
    if len(m) > MAX_PROC:
        raise InputError(f"{name}: at most {MAX_PROC} processes supported")
    out = [[to_int(v, f"{name} value", 0, 10**6) for v in row] for row in m]
    width = cols if cols is not None else len(out[0])
    if width < 1 or width > MAX_RES:
        raise InputError(f"{name}: number of resource types must be 1..{MAX_RES}")
    if any(len(r) != width for r in out):
        raise InputError(f"{name} matrix must be rectangular with {width} columns")
    return out


def _vector(v, name, cols):
    row = _matrix([v], name, cols)[0]
    return row


class Banker:
    def __init__(self, available, maximum, allocation, names=None):
        self.m = len(available) if available else 0
        self.available = _vector(available, "Available", self.m or None)
        self.maximum = _matrix(maximum, "Max", self.m)
        self.allocation = _matrix(allocation, "Allocation", self.m)
        self.n = len(self.maximum)
        if len(self.allocation) != self.n:
            raise InputError("Max and Allocation must have the same number of processes")
        self.names = list(names) if names else [f"P{i}" for i in range(self.n)]
        if len(self.names) != self.n or len(set(self.names)) != self.n:
            raise InputError("Process names must be unique and match matrix rows")
        for i in range(self.n):
            for j in range(self.m):
                if self.allocation[i][j] > self.maximum[i][j]:
                    raise InputError(f"{self.names[i]} allocation exceeds its maximum claim "
                                     f"for resource {j}")

    @property
    def need(self):
        return [[self.maximum[i][j] - self.allocation[i][j] for j in range(self.m)]
                for i in range(self.n)]

    def safety(self, available=None, allocation=None):
        """Return (is_safe, safe_sequence, steps). steps: (pid, work_before, work_after)."""
        work = list(available if available is not None else self.available)
        alloc = allocation if allocation is not None else self.allocation
        need = [[self.maximum[i][j] - alloc[i][j] for j in range(self.m)] for i in range(self.n)]
        finished, seq, steps = [False] * self.n, [], []
        progress = True
        while progress:
            progress = False
            for i in range(self.n):
                if not finished[i] and all(need[i][j] <= work[j] for j in range(self.m)):
                    before = list(work)
                    work = [work[j] + alloc[i][j] for j in range(self.m)]
                    finished[i] = True
                    seq.append(self.names[i])
                    steps.append((self.names[i], before, list(work)))
                    progress = True
        return all(finished), seq, steps

    def request(self, pid, req):
        """Try to grant a request. Returns (granted, message, sequence). State changes only if granted."""
        if pid not in self.names:
            raise InputError(f"Unknown process {pid!r}")
        i = self.names.index(pid)
        req = _vector(req, "Request", self.m)
        if any(req[j] > self.need[i][j] for j in range(self.m)):
            msg = f"DENIED: {pid} exceeded its maximum claim"
            log.warning("%s req=%s", msg, req)
            return False, msg, []
        if any(req[j] > self.available[j] for j in range(self.m)):
            msg = f"WAIT: resources not currently available for {pid}"
            log.info("%s req=%s", msg, req)
            return False, msg, []
        new_avail = [self.available[j] - req[j] for j in range(self.m)]
        new_alloc = [row[:] for row in self.allocation]
        new_alloc[i] = [new_alloc[i][j] + req[j] for j in range(self.m)]
        safe, seq, _ = self.safety(new_avail, new_alloc)
        if not safe:
            msg = f"DENIED: granting {req} to {pid} would leave the system in an UNSAFE state"
            log.warning("%s", msg)
            return False, msg, []
        self.available, self.allocation = new_avail, new_alloc
        msg = f"GRANTED: {pid} request {req}; safe sequence {' -> '.join(seq)}"
        log.info("%s", msg)
        return True, msg, seq


def detect_deadlock(available, allocation, request, names=None):
    """Classic multi-instance detection. Returns list of deadlocked process names."""
    m = len(available) if available else 0
    work = _vector(available, "Available", m or None)
    alloc = _matrix(allocation, "Allocation", m)
    req = _matrix(request, "Request", m)
    n = len(alloc)
    if len(req) != n:
        raise InputError("Allocation and Request must have the same number of processes")
    names = list(names) if names else [f"P{i}" for i in range(n)]
    finished = [all(v == 0 for v in alloc[i]) for i in range(n)]  # holds nothing -> cannot deadlock
    progress = True
    while progress:
        progress = False
        for i in range(n):
            if not finished[i] and all(req[i][j] <= work[j] for j in range(m)):
                work = [work[j] + alloc[i][j] for j in range(m)]
                finished[i] = True
                progress = True
    dead = [names[i] for i in range(n) if not finished[i]]
    log.info("deadlock detection: deadlocked=%s", dead)
    return dead


def wait_for_graph(allocation, request, names=None):
    """Edge Pi -> Pj if Pi requests a resource currently held by Pj."""
    n, m = len(allocation), len(allocation[0])
    names = list(names) if names else [f"P{i}" for i in range(n)]
    graph = {names[i]: [] for i in range(n)}
    for i in range(n):
        for j in range(n):
            if i != j and any(request[i][r] > 0 and allocation[j][r] > 0 for r in range(m)):
                graph[names[i]].append(names[j])
    return graph


def find_cycle(graph):
    """DFS cycle search. Returns a list of nodes forming a cycle, or None."""
    state, stack = {}, []

    def dfs(u):
        state[u] = 1
        stack.append(u)
        for v in graph.get(u, []):
            if state.get(v, 0) == 0:
                found = dfs(v)
                if found:
                    return found
            elif state[v] == 1:
                return stack[stack.index(v):] + [v]
        stack.pop()
        state[u] = 2
        return None

    for node in graph:
        if state.get(node, 0) == 0:
            cyc = dfs(node)
            if cyc:
                return cyc
    return None

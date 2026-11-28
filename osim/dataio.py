"""Loading datasets from JSON / CSV with friendly validation errors."""
import csv
import json
import os

from .logger import ROOT, get_logger
from .scheduler import Process, check_processes
from .validation import InputError

log = get_logger("dataio")
DATA = os.path.join(ROOT, "data")
MAX_FILE_BYTES = 2_000_000


def _read(path):
    path = os.path.expanduser(str(path).strip())
    if not os.path.isfile(path):
        raise InputError(f"File not found: {path}")
    if os.path.getsize(path) > MAX_FILE_BYTES:
        raise InputError("File too large (limit 2 MB)")
    return path


def load_json(path):
    path = _read(path)
    try:
        with open(path) as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        raise InputError(f"Invalid JSON in {os.path.basename(path)}: {exc}") from None
    log.info("loaded %s", path)
    return data


def load_processes(path):
    path = _read(path)
    procs = []
    try:
        if path.lower().endswith(".csv"):
            with open(path, newline="") as fh:
                for row in csv.DictReader(fh):
                    procs.append(Process.create(row.get("pid", ""), row.get("arrival"),
                                                row.get("burst"), row.get("priority") or 0))
        else:
            data = load_json(path)
            items = data["processes"] if isinstance(data, dict) else data
            for it in items:
                procs.append(Process.create(it.get("pid", ""), it.get("arrival"),
                                            it.get("burst"), it.get("priority", 0)))
    except (KeyError, TypeError, AttributeError):
        raise InputError("Process file must contain pid, arrival, burst[, priority] fields") from None
    check_processes(procs)
    log.info("loaded %d processes from %s", len(procs), path)
    return procs


def sample(name):
    return os.path.join(DATA, name)

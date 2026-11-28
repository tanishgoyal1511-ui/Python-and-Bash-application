"""Render captured terminal traces into PNG 'screenshots' (dark terminal style)."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS = [("outputs/demo_trace.txt", "01_demo_scheduling.png", 0, 48),
        ("outputs/demo_trace.txt", "02_demo_memory_deadlock_disk.png", 90, 62),
        ("outputs/menu_session_trace.txt", "03_menu_session.png", 0, 60),
        ("outputs/test_report.txt", "04_unit_tests.png", 0, 60),
        ("outputs/log_summary.txt", "05_log_summary.png", 0, 30)]


def render(src, dst, start, count):
    with open(os.path.join(ROOT, src)) as fh:
        lines = fh.read().splitlines()[start:start + count]
    longest = max((len(l) for l in lines), default=40)
    fig = plt.figure(figsize=(min(16, max(8, longest * 0.085 + 0.6)), 0.19 * len(lines) + 0.7))
    fig.patch.set_facecolor("#1e1e1e")
    fig.text(0.01, 0.99, "\n".join(lines), family="monospace", fontsize=8, va="top", color="#d4d4d4")
    fig.savefig(os.path.join(ROOT, "outputs", "trace_images", dst), dpi=110, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote outputs/trace_images/" + dst)


if __name__ == "__main__":
    for job in JOBS:
        try:
            render(*job)
        except FileNotFoundError:
            print("skip (missing)", job[0], file=sys.stderr)

"""Matplotlib charts. Degrades gracefully (returns None) if matplotlib is missing."""
import os

from .logger import get_logger

log = get_logger("charts")


def _plt():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        return plt
    except Exception as exc:  # noqa: BLE001
        log.warning("matplotlib unavailable (%s); chart skipped", exc)
        return None


def _save(plt, fig, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    log.info("chart saved: %s", path)
    return path


def bar_groups(path, title, categories, series, ylabel, xlabel=""):
    plt = _plt()
    if not plt:
        return None
    n, width = len(series), 0.8 / len(series)
    fig, ax = plt.subplots(figsize=(max(7, len(categories) * 1.4), 4.5))
    for i, (name, vals) in enumerate(series.items()):
        xs = [x - 0.4 + width * (i + 0.5) for x in range(len(categories))]
        bars = ax.bar(xs, vals, width, label=name)
        if n <= 2:
            ax.bar_label(bars, fmt="%.1f", fontsize=7)
    ax.set_xticks(range(len(categories)))
    ax.set_xticklabels(categories, rotation=15, ha="right", fontsize=8)
    ax.set_title(title); ax.set_ylabel(ylabel); ax.set_xlabel(xlabel)
    ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=8)
    return _save(plt, fig, path)


def line_chart(path, title, xs, series, xlabel, ylabel):
    plt = _plt()
    if not plt:
        return None
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    for name, ys in series.items():
        ax.plot(xs, ys, marker="o", markersize=4, label=name)
    ax.set_title(title); ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
    ax.set_xticks(list(xs)); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    return _save(plt, fig, path)


def gantt_chart(path, title, results):
    plt = _plt()
    if not plt:
        return None
    pids = sorted({seg[0] for r in results for seg in r.timeline if seg[0] != "IDLE"})
    cmap = plt.get_cmap("tab20")
    colors = {p: cmap(i % 20) for i, p in enumerate(pids)}
    colors["IDLE"] = "#cccccc"
    fig, axes = plt.subplots(len(results), 1, figsize=(10, 1.0 * len(results) + 1.2),
                             sharex=True, squeeze=False)
    for ax, res in zip([a[0] for a in axes], results):
        for pid, s, e in res.timeline:
            ax.barh(0, e - s, left=s, color=colors[pid], edgecolor="black", linewidth=0.5)
            if e - s >= 1:
                ax.text(s + (e - s) / 2, 0, pid, ha="center", va="center", fontsize=6)
        ax.set_yticks([])
        ax.set_ylabel(res.algorithm, rotation=0, ha="right", va="center", fontsize=7)
    axes[-1][0].set_xlabel("Time units")
    axes[0][0].set_title(title)
    return _save(plt, fig, path)

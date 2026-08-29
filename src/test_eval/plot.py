"""Plots for the vebtan test evaluation. Each plot skips itself if the file lacks the data."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402

SERIES = "#2a78d6"
MUTED = "#52514e"


def _axes(xlabel, ylabel):
    """Title is deliberately omitted: the figures are captioned in the paper."""
    _, ax = plt.subplots(figsize=(9, 4.5))
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, color="#e3e2df", linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    return ax


def _save(out):
    plt.savefig(out, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  wrote {out.name}")


def plot_capacity_fade(df, config, out):
    """Capacity per full discharge over cycle count. Needs a test that ages the cell."""
    points = df.dropna(subset=["Capacity[Ah]"])
    if len(points) < 2:
        print("  only one capacity measurement, no fade to plot")
        return
    ax = _axes("Equivalent full cycles", "Capacity [Ah]")
    ax.plot(
        points["EquivalentFullCycles"], points["Capacity[Ah]"], "o-", color=SERIES, markersize=4
    )
    ax.axhline(config.c_ref, color=MUTED, linestyle="--", linewidth=1)
    ax.annotate(
        f"nominal {config.c_ref} Ah (100%) ",
        (points["EquivalentFullCycles"].max(), config.c_ref),
        color=MUTED,
        va="bottom",
        ha="right",
    )
    ax.axhline(0.8 * config.c_ref, color=MUTED, linestyle=":", linewidth=1)
    ax.annotate(
        "80 % ",
        (points["EquivalentFullCycles"].max(), 0.8 * config.c_ref),
        color=MUTED,
        va="bottom",
        ha="right",
    )
    _save(out)


def plot_resistance_growth(df, config, out):
    """Internal resistance of every current step over cycle count."""
    points = df.dropna(subset=["Capacity[Ah]", "EquivalentFullCycles"])
    if len(points) < 2:
        print("  not an aging test, no resistance growth to plot")
        return
    points = df.dropna(subset=["InternalResistance[ohm]"])
    ax = _axes("Equivalent full cycles", "Internal resistance [mΩ]")
    ax.plot(
        points["EquivalentFullCycles"],
        points["InternalResistance[ohm]"] * 1000,
        "o",
        color=SERIES,
        markersize=3,
        alpha=0.5,
    )
    _save(out)


def plot_ocv(ocv_blocks, config, out):
    """Open-circuit voltage over state of charge. Needs a test with rest phases."""
    if len(ocv_blocks) == 0:
        print("  no rest phases in this test, no OCV to plot")
        return
    ax = _axes("State of charge", "Voltage [V]")
    for block in ocv_blocks:
        ax.plot(block["SOC"], block["Voltage[V]"], color=SERIES, linewidth=1.5)
    _save(out)

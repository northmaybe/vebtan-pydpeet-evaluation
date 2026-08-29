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


def plot_temperature(df, config, out):
    """Cell temperature over cycle count.

    The y-axis is limited to physically plausible values: a defective sensor reading
    (here a single sample at 377 °C) would otherwise flatten the whole curve.
    """
    temperature = df["Temperature[°C]"]
    plausible = temperature[temperature < 100]
    ax = _axes("Equivalent full cycles", "Temperature [°C]")
    ax.plot(df["EquivalentFullCycles"], temperature, color=SERIES, linewidth=0.6)
    ax.set_ylim(plausible.min() - 2, plausible.max() + 2)
    _save(out)


def plot_current(df, config, out, cycles=None):
    """Charge (positive) and discharge (negative) current over cycle count.

    With `cycles` set, only the first that many cycles are drawn; over the full test the
    traces overlap into a solid block, which shows the envelope but not the shape. The
    right axis gives the same current as a C-rate, i.e. relative to the nominal capacity
    from the db json.
    """
    window = df if cycles is None else df[df["EquivalentFullCycles"] <= cycles]
    ax = _axes("Equivalent full cycles", "Current [A]")
    ax.plot(
        window["EquivalentFullCycles"],
        window["Current[A]"],
        color=SERIES,
        linewidth=1.2 if cycles else 0.5,
    )
    ax.axhline(0, color=MUTED, linewidth=0.8)
    c_rate = ax.secondary_yaxis(
        "right", functions=(lambda a: a / config.c_ref, lambda c: c * config.c_ref)
    )
    c_rate.set_ylabel("Current [C]")
    _save(out)

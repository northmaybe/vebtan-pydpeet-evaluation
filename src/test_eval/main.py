"""Evaluate vebtan test files: capacity fade, resistance growth and OCV.

Every parquet/json pair in the data directory is evaluated on its own. A file only
yields what its test schedule contains: a cycling test ages the cell (capacity fade,
resistance growth), a check-up rests it (OCV). Plots that have no data are skipped.
"""

from dataclasses import replace
from pathlib import Path

from pydpeet import (
    PrimitiveConfig,
    add_capacity,
    add_equivalent_full_cycles,
    add_primitive_segments,
    add_resistance_internal,
    add_soh,
    extract_ocv_iocv,
)
from pydpeet.vebtan.read import read_db_parquet_battery_config_pair

from test_eval.plot import (
    plot_capacity_fade,
    plot_current,
    plot_ocv,
    plot_resistance_growth,
    plot_temperature,
)

DATA_DIR = Path(__file__).resolve().parents[2] / "tests/vebtan-example"
OUT_DIR = Path(__file__).resolve().parents[2] / "tests/out"
MIN_ROWS = 1000  # below this a test was aborted and holds no measurement


def build_config(entries):
    """Take the db config and correct what the database cannot know: negative
    resistances are an artefact of the Neware cycler, not of the cell."""
    return replace(entries[0][0], ignore_negative_resistance_values=True)


def evaluate_capacity(df, df_primitives, config):
    """How much charge the cell still holds, per full discharge. Needs c_ref for SOH.

    voltage_intervall is widened here only: a discharge counts as "full" if it ends
    within 4% of the minimum voltage. The default 1% (25 mV) is narrower than the
    73 mV the voltage drops between two logged samples, so whether a valid discharge
    is accepted comes down to when the logger happened to sample. Widening it here
    rather than in build_config keeps the default for add_soc, which OCV relies on.
    """
    config = replace(config, voltage_intervall=0.04)
    df = add_equivalent_full_cycles(df, config=config, verbose=False)
    df = add_capacity(df, df_primitives, config=config, verbose=False)
    return add_soh(df, config=config, verbose=False)


def evaluate_resistance(df, config):
    """Internal resistance: R = dV/dI at every current step."""
    return add_resistance_internal(df, config=config, verbose=False)


def evaluate_ocv(df_primitives, config):
    """Open-circuit voltage: needs rest phases (pauses) so the cell can relax."""
    return extract_ocv_iocv(df_primitives=df_primitives, config=config, visualize=False)


def evaluate_file(parquet):
    """Run all three evaluations on one test file and plot whatever it supports."""
    df, entries = read_db_parquet_battery_config_pair(str(parquet))
    config = build_config(entries)
    print(f"{parquet.stem}  [{config.cell_name}, {len(df)} rows]")

    if len(df) < MIN_ROWS:
        print("  aborted test, nothing to evaluate")
        return

    df_primitives = add_primitive_segments(df, config=PrimitiveConfig.DEFAULT)
    df = evaluate_capacity(df, df_primitives, config)
    df = evaluate_resistance(df, config)
    ocv_blocks = evaluate_ocv(df_primitives, config)

    plot_capacity_fade(df, config, OUT_DIR / f"{parquet.stem}-capacity.png")
    plot_resistance_growth(df, config, OUT_DIR / f"{parquet.stem}-resistance.png")
    plot_ocv(ocv_blocks, config, OUT_DIR / f"{parquet.stem}-ocv.png")
    plot_temperature(df, config, OUT_DIR / f"{parquet.stem}-temperature.png")
    plot_current(df, config, OUT_DIR / f"{parquet.stem}-current-small.png", cycles=12)
    plot_current(df, config, OUT_DIR / f"{parquet.stem}-current-big.png")


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    for parquet in sorted(DATA_DIR.glob("*.parquet")):
        evaluate_file(parquet)


if __name__ == "__main__":
    main()

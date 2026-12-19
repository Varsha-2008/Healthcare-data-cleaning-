"""End-to-end pipeline: raw CSV -> cleaned, analysis-ready CSV + quality report."""
import argparse
import json
import logging

import pandas as pd

from . import cleaning as c
from . import config, validation

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("pipeline")


def run(input_path=config.RAW_PATH, output_path=config.PROCESSED_PATH,
        report_path=config.REPORT_PATH, salt=config.SALT) -> pd.DataFrame:
    log.info("Loading %s", input_path)
    df = pd.read_csv(input_path, dtype=str)
    df = c.standardize_columns(df)
    before = validation.profile(df)

    steps = [
        ("clean text", c.clean_text),
        ("remove duplicates", c.remove_duplicates),
        ("standardize gender", c.standardize_gender),
        ("parse dates", c.parse_dates),
        ("coerce numeric", c.coerce_numeric),
        ("split blood pressure", c.split_blood_pressure),
        ("fix temperature units", c.fix_temperature_units),
        ("apply valid ranges", c.apply_valid_ranges),
        ("fix date logic", c.fix_date_logic),
        ("impute missing", c.impute_missing),
        ("add features", c.add_features),
        ("anonymize", lambda d: c.anonymize(d, salt)),
    ]
    for name, fn in steps:
        n = len(df)
        df = fn(df)
        log.info("%-24s rows: %d -> %d", name, n, len(df))

    checks = validation.validate_clean(df)
    report = {"before": before, "after": validation.profile(df), "checks": checks}
    output_path, report_path = map(lambda p: pd.io.common.stringify_path(p), (output_path, report_path))
    df.to_csv(output_path, index=False)
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    log.info("Saved %s and %s", output_path, report_path)
    if not all(checks.values()):
        log.warning("Failed checks: %s", [k for k, v in checks.items() if not v])
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Healthcare data cleaning pipeline")
    ap.add_argument("--input", default=str(config.RAW_PATH))
    ap.add_argument("--output", default=str(config.PROCESSED_PATH))
    ap.add_argument("--report", default=str(config.REPORT_PATH))
    ap.add_argument("--salt", default=config.SALT)
    a = ap.parse_args()
    run(a.input, a.output, a.report, a.salt)

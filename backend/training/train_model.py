"""
Train a custom accident risk model from a CSV dataset.

This script is intentionally isolated from the live app model path so
training work does not change project behavior unless the user promotes
the trained artifact manually.
"""

from __future__ import annotations

import argparse
from datetime import datetime, UTC
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.ml_model.model import AccidentRiskModel
from training.dataset_presets import (
    get_us_accidents_usecols,
    prepare_default_dataset,
    prepare_us_accidents_dataset,
)

DEFAULT_TARGET_COLUMN = "accident_risk"
DEFAULT_OUTPUT = Path("training/output/custom_risk_model.joblib")
DEFAULT_REPORT = Path("training/output/training_report.json")
DEFAULT_CHUNK_SIZE = 100_000
DEFAULT_US_ACCIDENTS_SAMPLE_SIZE = 250_000


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train a custom accident risk model from a CSV file."
    )
    parser.add_argument(
        "--data",
        required=True,
        help="Path to the training CSV file, for example training/data/your_data.csv",
    )
    parser.add_argument(
        "--preset",
        choices=["default", "us_accidents"],
        default="default",
        help="Dataset preset. Use us_accidents to auto-map the Kaggle US-Accidents dataset.",
    )
    parser.add_argument(
        "--target",
        default=DEFAULT_TARGET_COLUMN,
        help=f"Target column name. Default: {DEFAULT_TARGET_COLUMN}",
    )
    parser.add_argument(
        "--model-type",
        choices=["gb", "rf"],
        default="gb",
        help="Model type: gb=GradientBoosting, rf=RandomForest",
    )
    parser.add_argument(
        "--output",
        default=str(DEFAULT_OUTPUT),
        help=f"Output path for the trained model. Default: {DEFAULT_OUTPUT}",
    )
    parser.add_argument(
        "--rows",
        type=int,
        default=None,
        help="Optional row limit for faster experiments on large CSVs.",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=DEFAULT_CHUNK_SIZE,
        help=f"Chunk size for large CSV processing. Default: {DEFAULT_CHUNK_SIZE}",
    )
    parser.add_argument(
        "--train-sample-size",
        type=int,
        default=DEFAULT_US_ACCIDENTS_SAMPLE_SIZE,
        help=(
            "Maximum number of training rows kept in memory for large presets. "
            f"Default: {DEFAULT_US_ACCIDENTS_SAMPLE_SIZE}"
        ),
    )
    parser.add_argument(
        "--report",
        default=str(DEFAULT_REPORT),
        help=f"Path for the training report JSON. Default: {DEFAULT_REPORT}",
    )
    return parser.parse_args()


def _load_default_dataset(args: argparse.Namespace) -> tuple[pd.DataFrame, pd.Series, dict]:
    df = pd.read_csv(args.data)
    if args.rows is not None:
        df = df.head(args.rows).copy()

    X, y = prepare_default_dataset(df, args.target)
    details = {
        "rows_seen": len(df),
        "rows_kept_for_training": len(df),
        "sampling_mode": "full_dataframe",
    }
    return X, y, details


def _load_us_accidents_dataset(args: argparse.Namespace) -> tuple[pd.DataFrame, pd.Series, dict]:
    data_path = Path(args.data)
    usecols = get_us_accidents_usecols(args.target)
    sample_size = args.train_sample_size

    chunks = pd.read_csv(
        data_path,
        usecols=lambda col: col in usecols,
        chunksize=args.chunk_size,
        low_memory=False,
    )

    sampled_X = None
    sampled_y = None
    sampled_priority = None
    rows_seen = 0
    chunk_count = 0
    limit_reached = False

    for chunk in chunks:
        chunk_count += 1

        if args.rows is not None:
            remaining = args.rows - rows_seen
            if remaining <= 0:
                limit_reached = True
                break
            if len(chunk) > remaining:
                chunk = chunk.head(remaining).copy()
                limit_reached = True

        rows_seen += len(chunk)
        X_chunk, y_chunk = prepare_us_accidents_dataset(chunk, args.target)

        priorities = np.random.random(len(X_chunk))
        X_chunk = X_chunk.reset_index(drop=True)
        y_chunk = y_chunk.reset_index(drop=True)

        if sampled_X is None:
            sampled_X = X_chunk
            sampled_y = y_chunk
            sampled_priority = priorities
        else:
            combined_X = pd.concat([sampled_X, X_chunk], ignore_index=True)
            combined_y = pd.concat([sampled_y, y_chunk], ignore_index=True)
            combined_priority = np.concatenate([sampled_priority, priorities])

            if len(combined_X) > sample_size:
                keep_idx = np.argpartition(combined_priority, sample_size - 1)[:sample_size]
                sampled_X = combined_X.iloc[keep_idx].reset_index(drop=True)
                sampled_y = combined_y.iloc[keep_idx].reset_index(drop=True)
                sampled_priority = combined_priority[keep_idx]
            else:
                sampled_X = combined_X
                sampled_y = combined_y
                sampled_priority = combined_priority

        print(
            f"Processed chunk {chunk_count}: rows_seen={rows_seen}, "
            f"sample_size={len(sampled_X)}"
        )

        if limit_reached:
            break

    if sampled_X is None or sampled_y is None:
        raise ValueError("No rows were loaded from the CSV.")

    details = {
        "rows_seen": int(rows_seen),
        "rows_kept_for_training": int(len(sampled_X)),
        "sampling_mode": "uniform_priority_sample_over_full_scan",
        "chunk_count": int(chunk_count),
        "chunk_size": int(args.chunk_size),
        "train_sample_size": int(sample_size),
    }
    return sampled_X, sampled_y, details


def _write_report(
    report_path: Path,
    args: argparse.Namespace,
    data_details: dict,
    metrics: dict,
    output_path: Path,
) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "data_path": str(Path(args.data).resolve()),
        "preset": args.preset,
        "target": args.target,
        "model_type": args.model_type,
        "output_model_path": str(output_path.resolve()),
        "report_path": str(report_path.resolve()),
        "metrics": metrics,
        **data_details,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")


def main() -> None:
    args = parse_args()
    data_path = Path(args.data)
    output_path = Path(args.output)
    report_path = Path(args.report)

    if not data_path.exists():
        raise FileNotFoundError(f"Training data not found: {data_path}")

    if args.preset == "us_accidents":
        X, y, data_details = _load_us_accidents_dataset(args)
    else:
        X, y, data_details = _load_default_dataset(args)

    model = AccidentRiskModel(str(output_path))
    metrics = model.train(X, y, model_type=args.model_type)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    model.save()
    _write_report(report_path, args, data_details, metrics, output_path)

    print("Training completed successfully.")
    print(f"Rows scanned: {data_details['rows_seen']}")
    print(f"Rows kept for training: {data_details['rows_kept_for_training']}")
    print(f"Preset: {args.preset}")
    print(f"Model type: {args.model_type}")
    print(f"Saved model: {output_path}")
    print(f"Training report: {report_path}")
    print(f"Metrics: {metrics}")
    print("Live backend model unchanged.")
    print(
        "If you want to use this model in the app, copy it to models/risk_model.joblib"
    )


if __name__ == "__main__":
    main()

"""Dataset-specific preparation helpers for isolated training workflows."""

from __future__ import annotations

import re

import numpy as np
import pandas as pd


FEATURE_COLUMNS = [
    "traffic_density",
    "weather",
    "time_of_day",
    "road_type",
    "speed",
    "driver_experience",
    "vehicle_type",
    "visibility_distance",
    "driver_alertness",
    "location_zone_risk",
    "road_condition",
    "traffic_flow",
    "speed_variance",
]

US_ACCIDENTS_REQUIRED_COLUMNS = [
    "Severity",
    "Start_Time",
    "Weather_Condition",
    "Visibility(mi)",
    "Street",
]

US_ACCIDENTS_OPTIONAL_COLUMNS = [
    "Distance(mi)",
    "Traffic_Signal",
    "Crossing",
    "Junction",
    "Stop",
    "Station",
    "Amenity",
    "Precipitation(in)",
    "Speed_Limit",
    "Speed_Limit(mph)",
]


def get_us_accidents_usecols(target_column: str | None = None) -> list[str]:
    usecols = list(US_ACCIDENTS_REQUIRED_COLUMNS + US_ACCIDENTS_OPTIONAL_COLUMNS)
    if target_column and target_column not in usecols:
        usecols.append(target_column)
    return usecols


def prepare_default_dataset(df: pd.DataFrame, target_column: str) -> tuple[pd.DataFrame, pd.Series]:
    missing_features = [col for col in FEATURE_COLUMNS if col not in df.columns]
    if missing_features:
        raise ValueError(
            "Missing required feature columns: " + ", ".join(missing_features)
        )

    if target_column not in df.columns:
        raise ValueError(f"Missing target column: {target_column}")

    X = df[FEATURE_COLUMNS].copy()
    y = df[target_column].copy()
    return X, y


def prepare_us_accidents_dataset(df: pd.DataFrame, target_column: str | None = None) -> tuple[pd.DataFrame, pd.Series]:
    missing = [col for col in US_ACCIDENTS_REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(
            "US-Accidents dataset is missing required columns: " + ", ".join(missing)
        )

    prepared = pd.DataFrame()

    start_time = pd.to_datetime(df["Start_Time"], errors="coerce")
    prepared["time_of_day"] = start_time.dt.hour.map(_bucket_hour)
    prepared["time_of_day"] = prepared["time_of_day"].fillna("afternoon")

    prepared["weather"] = df["Weather_Condition"].fillna("clear").map(_map_weather)
    prepared["road_type"] = df.apply(_infer_road_type, axis=1)

    prepared["visibility_distance"] = (
        pd.to_numeric(df["Visibility(mi)"], errors="coerce")
        .fillna(1.0)
        .clip(lower=0.1, upper=0.31)  # roughly cap at ~500m for compatibility
        * 1609.34
    ).round(2)

    prepared["road_condition"] = df.apply(_infer_road_condition, axis=1)
    prepared["traffic_density"] = df.apply(_infer_traffic_density, axis=1).clip(0, 100)
    prepared["traffic_flow"] = (
        prepared["traffic_density"] * 0.85
        + np.where(prepared["road_type"] == "highway", 8, 0)
    ).clip(0, 100).round(2)
    prepared["location_zone_risk"] = df.apply(_infer_zone_risk, axis=1)
    prepared["speed"] = df.apply(_infer_speed, axis=1).clip(20, 150)
    prepared["speed_variance"] = df.apply(_infer_speed_variance, axis=1).clip(0, 40)

    # These are not usually present in public bulk crash datasets, so we use
    # stable defaults to keep compatibility with the live app schema.
    prepared["driver_experience"] = "intermediate"
    prepared["vehicle_type"] = "sedan"
    prepared["driver_alertness"] = df.apply(_infer_driver_alertness, axis=1).clip(20, 95)

    if target_column and target_column in df.columns:
        y = df[target_column].copy()
    else:
        # US-Accidents is accident-only data, so we use higher severity as a
        # proxy target. This trains a severity-oriented risk model, not a true
        # accident-occurrence model.
        y = (pd.to_numeric(df["Severity"], errors="coerce").fillna(2) >= 3).astype(int)

    return prepared[FEATURE_COLUMNS], y


def _bucket_hour(hour: float | int | None) -> str | None:
    if pd.isna(hour):
        return None
    hour = int(hour)
    if 5 <= hour < 12:
        return "morning"
    if 12 <= hour < 17:
        return "afternoon"
    if 17 <= hour < 21:
        return "evening"
    return "night"


def _map_weather(value: str) -> str:
    text = str(value).lower()
    if any(token in text for token in ["snow", "sleet", "blizzard", "ice pellets"]):
        return "snow"
    if any(token in text for token in ["fog", "mist", "smoke", "haze"]):
        return "fog"
    if any(token in text for token in ["rain", "drizzle", "shower", "thunderstorm"]):
        return "rain"
    if any(token in text for token in ["cloud", "overcast"]):
        return "cloudy"
    return "clear"


def _infer_road_type(row: pd.Series) -> str:
    street = str(row.get("Street", "")).lower()
    highway_pattern = r"\b(i-\d+|interstate|hwy|highway|fwy|freeway|turnpike|route)\b"
    if re.search(highway_pattern, street):
        return "highway"

    urban_markers = _boolish(row.get("Traffic_Signal")) + _boolish(row.get("Crossing")) + _boolish(row.get("Junction"))
    if urban_markers >= 2:
        return "city"
    if urban_markers == 1:
        return "urban"
    return "rural"


def _infer_road_condition(row: pd.Series) -> str:
    weather = str(row.get("Weather_Condition", "")).lower()
    precip = pd.to_numeric(row.get("Precipitation(in)"), errors="coerce")
    if "ice" in weather or "freezing" in weather or "sleet" in weather:
        return "icy"
    if "snow" in weather:
        return "icy"
    if (not pd.isna(precip) and precip > 0) or "rain" in weather or "drizzle" in weather:
        return "wet"
    return "dry"


def _infer_traffic_density(row: pd.Series) -> float:
    score = 20.0
    score += 20 * _boolish(row.get("Junction"))
    score += 15 * _boolish(row.get("Traffic_Signal"))
    score += 10 * _boolish(row.get("Crossing"))
    score += 8 * _boolish(row.get("Stop"))
    score += 6 * _boolish(row.get("Station"))
    score += 5 * _boolish(row.get("Amenity"))

    distance = pd.to_numeric(row.get("Distance(mi)"), errors="coerce")
    if not pd.isna(distance):
        score += min(float(distance) * 10, 20)

    return round(score, 2)


def _infer_zone_risk(row: pd.Series) -> str:
    score = (
        2 * _boolish(row.get("Junction"))
        + 2 * _boolish(row.get("Crossing"))
        + 2 * _boolish(row.get("Traffic_Signal"))
        + _boolish(row.get("Stop"))
    )
    if score >= 4:
        return "high"
    if score >= 2:
        return "medium"
    return "low"


def _infer_speed(row: pd.Series) -> float:
    for candidate in ["Speed_Limit(mph)", "Speed_Limit"]:
        if candidate in row.index:
            speed_limit = pd.to_numeric(row.get(candidate), errors="coerce")
            if not pd.isna(speed_limit):
                return float(speed_limit)

    road_type = _infer_road_type(row)
    defaults = {
        "highway": 70.0,
        "city": 35.0,
        "urban": 40.0,
        "rural": 50.0,
    }
    return defaults[road_type]


def _infer_speed_variance(row: pd.Series) -> float:
    variance = 5.0
    variance += 6 * _boolish(row.get("Junction"))
    variance += 4 * _boolish(row.get("Traffic_Signal"))
    variance += 3 * _boolish(row.get("Crossing"))
    weather = str(row.get("Weather_Condition", "")).lower()
    if any(token in weather for token in ["rain", "snow", "fog", "ice"]):
        variance += 6
    return variance


def _infer_driver_alertness(row: pd.Series) -> float:
    alertness = 85.0
    start_time = pd.to_datetime(row.get("Start_Time"), errors="coerce")
    if not pd.isna(start_time):
        hour = int(start_time.hour)
        if hour >= 23 or hour < 5:
            alertness -= 25
        elif 21 <= hour < 23:
            alertness -= 10
    weather = str(row.get("Weather_Condition", "")).lower()
    if any(token in weather for token in ["fog", "snow", "rain"]):
        alertness -= 8
    return alertness


def _boolish(value: object) -> int:
    if isinstance(value, (bool, np.bool_)):
        return int(value)
    text = str(value).strip().lower()
    return int(text in {"1", "true", "t", "yes", "y"})

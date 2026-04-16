# Custom Model Training

This folder is isolated from the live backend model.

What this means:
- Training here does not change the project behavior by default.
- The running backend continues to use `backend/models/risk_model.joblib`.
- Your custom-trained model will be saved separately first.

## Files

- `train_model.py`: train a custom model from your CSV data
- `data/`: put your own training dataset here
- `output/`: generated custom model files are saved here

## Expected dataset format

Your CSV should contain these feature columns:

- `traffic_density`
- `weather`
- `time_of_day`
- `road_type`
- `speed`
- `driver_experience`
- `vehicle_type`
- `visibility_distance`
- `driver_alertness`
- `location_zone_risk`
- `road_condition`
- `traffic_flow`
- `speed_variance`

And one target column:

- `accident_risk`

The target should usually be:
- `0` for lower risk
- `1` for higher risk

## Train your custom model

From `backend` run:

```powershell
.\.venv\Scripts\python.exe training\train_model.py --data training\data\your_data.csv
```

Optional arguments:

```powershell
.\.venv\Scripts\python.exe training\train_model.py --data training\data\your_data.csv --model-type rf --output training\output\my_model.joblib
```

## Train from a real bulk dataset

Recommended starter dataset:

- `US-Accidents (2016-2023)` on Kaggle:
  https://www.kaggle.com/datasets/sobhanmoosavi/us-accidents

Why this one:

- large bulk dataset
- includes time, weather, visibility, and road-context features
- works reasonably well with this project after feature engineering

Important limitation:

- US-Accidents is an accident-only dataset, so this preset trains a
  severity-oriented proxy model using `Severity >= 3` as the target when you
  do not provide your own target column. That is useful for prototyping, but it
  is not the same as a true accident-occurrence model.

Example command:

```powershell
.\.venv\Scripts\python.exe training\train_model.py --data training\data\US_Accidents_March23.csv --preset us_accidents --rows 50000
```

Notes:

- `--rows` is helpful for fast experiments on large files
- if your US-Accidents file also has your own label column, pass `--target your_label`
- the preset auto-maps common columns like `Start_Time`, `Weather_Condition`, `Visibility(mi)`, and `Street`

## Use your trained model in the project

Training does not replace the live model automatically.

If you are happy with the new model, copy it over the app model manually:

```powershell
Copy-Item training\output\custom_risk_model.joblib models\risk_model.joblib -Force
```

Then restart the backend.

## Safety

If training fails or your CSV is not ready, nothing in the live project changes.

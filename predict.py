import numpy as np
import pandas as pd

from pathlib import Path

from catboost import CatBoostRegressor

from features import INPUT_FEATURES, prepare_features

# Find the saved model
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "rent_model.cbm"

# Load the trained model
if not MODEL_PATH.exists():
    raise FileNotFoundError(
        "rent_model.cbm not found inside the models folder! "
        "Run train_model.py first."
    )

model = CatBoostRegressor()
model.load_model(str(MODEL_PATH))


def predict_rent(property_data):

    # Check that all required inputs exist
    for feature in INPUT_FEATURES:
        if feature not in property_data:
            raise ValueError(
                f"Missing property information: {feature}"
            )

    # Convert user input into a DataFrame
    input_data = pd.DataFrame(
        [property_data],
        columns=INPUT_FEATURES
    )

    features = prepare_features(input_data)

    if features[["BHK", "Size", "Bathroom"]].isna().any(axis=None):
        raise ValueError("BHK, Size and Bathroom must be numbers.")

    # Model predicts log(rent), convert back to rupees
    predicted_rent = np.expm1(model.predict(features)[0])

    return round(float(predicted_rent))

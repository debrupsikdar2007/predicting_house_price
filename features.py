import pandas as pd

NUMERIC_FEATURES = ["BHK", "Size", "Bathroom"]

CATEGORICAL_FEATURES = [
    "City",
    "Furnishing Status",
    "Area Type",
    "Tenant Preferred"
]

# Inputs the website form sends (do not change: the HTML/JS depend on these)
INPUT_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

# Extra columns the model computes itself from the inputs above
ENGINEERED_FEATURES = ["Size per BHK", "Bathrooms per BHK"]

FEATURES = INPUT_FEATURES + ENGINEERED_FEATURES

TARGET = "Rent"


def prepare_features(df):
    """Build the exact feature table used for both training and prediction."""
    data = df[INPUT_FEATURES].copy()

    for column in NUMERIC_FEATURES:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    bhk = data["BHK"].clip(lower=1)
    data["Size per BHK"] = data["Size"] / bhk
    data["Bathrooms per BHK"] = data["Bathroom"] / bhk

    for column in CATEGORICAL_FEATURES:
        data[column] = data[column].astype(str)

    return data[FEATURES]

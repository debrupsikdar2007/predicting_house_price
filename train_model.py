import pandas as pd
import numpy as np

from pathlib import Path

from catboost import CatBoostRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from features import (
    CATEGORICAL_FEATURES,
    INPUT_FEATURES,
    TARGET,
    prepare_features
)


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "house_rent.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "rent_model.cbm"


# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

def load_dataset():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    required_columns = INPUT_FEATURES + [TARGET]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing dataset columns: {missing_columns}"
        )

    df = df[required_columns].copy()

    for column in ["BHK", "Size", "Bathroom", TARGET]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Remove invalid rows
    df = df.dropna(subset=[TARGET, "BHK", "Size", "Bathroom"])
    df = df[df[TARGET] > 0]
    df = df.drop_duplicates()

    print("Dataset loaded successfully!")
    print("Total usable records:", len(df))

    return df


# --------------------------------------------------
# MODEL
# --------------------------------------------------

def create_model():

    return CatBoostRegressor(
        loss_function="RMSE",
        iterations=3000,
        learning_rate=0.03,
        depth=6,
        l2_leaf_reg=3,
        random_seed=42,
        od_type="Iter",
        od_wait=200,
        verbose=200
    )


# --------------------------------------------------
# TRAIN MODEL
# --------------------------------------------------

def train_model():

    df = load_dataset()

    X = prepare_features(df)

    # Rent is very skewed, so the model learns log(rent)
    y = np.log1p(df[TARGET])

    # 80% train / 20% final test
    X_train_full, X_test, y_train_full, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Small validation set (taken from the training part only)
    # used to stop training at the right time
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_full, y_train_full, test_size=0.1, random_state=42
    )

    print("\nTraining CatBoost model...")
    print("Training records:", len(X_train))
    print("Validation records:", len(X_val))
    print("Testing records:", len(X_test))

    model = create_model()

    model.fit(
        X_train,
        y_train,
        cat_features=CATEGORICAL_FEATURES,
        eval_set=(X_val, y_val),
        use_best_model=True
    )

    print("Training completed!")


    # --------------------------------------------------
    # EVALUATION (in rupees)
    # --------------------------------------------------

    predictions = np.expm1(model.predict(X_test))
    actual = np.expm1(y_test)

    mae = mean_absolute_error(actual, predictions)
    rmse = np.sqrt(mean_squared_error(actual, predictions))
    r2 = r2_score(actual, predictions)
    log_r2 = r2_score(y_test, np.log1p(predictions))

    print("\nMODEL PERFORMANCE")
    print("-------------------------")

    print(f"MAE:  ₹{mae:,.2f}")
    print(f"RMSE: ₹{rmse:,.2f}")
    print(f"R² Score (rent): {r2:.4f}")
    print(f"R² Score (log rent): {log_r2:.4f}")


    # --------------------------------------------------
    # SAVE MODEL
    # --------------------------------------------------

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    model.save_model(str(MODEL_PATH))

    print("\nModel saved successfully!")
    print("Location:", MODEL_PATH)


# --------------------------------------------------
# MAIN
# --------------------------------------------------

if __name__ == "__main__":
    train_model()

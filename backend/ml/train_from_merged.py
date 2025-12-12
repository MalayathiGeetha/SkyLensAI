import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.ensemble import RandomForestRegressor
import joblib
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "merged_real_estate_dataset.csv")
MODEL_PATH = os.path.join(BASE_DIR, "ml", "merged_baseline_model.pkl")

# 1. Load merged dataset
df = pd.read_csv(DATA_PATH)

# 2. Define target and features
target_col = "price_lakhs"
numeric_features = [
    "area_sqft",
    "bhk",
    "bath",
    "age_years",
    "power_reliability_score",
    "internet_speed_score",
    "water_supply_score",
    "greenery_score",
    "road_quality_score",
    "pollution_score",
    "noise_level_score",
    "num_schools_nearby",
    "num_hospitals_nearby",
    "num_parks_nearby",
    "metro_distance_km",
]
categorical_features = ["property_type", "locality"]

X = df[numeric_features + categorical_features]
y = df[target_col]

# 3. Preprocessor
numeric_transformer = "passthrough"
categorical_transformer = OneHotEncoder(handle_unknown="ignore")

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numeric_features),
        ("cat", categorical_transformer, categorical_features),
    ]
)

# 4. Model
model = RandomForestRegressor(n_estimators=150, random_state=42)

pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model),
    ]
)

# 5. Train / test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42
)

pipeline.fit(X_train, y_train)

# 6. Evaluate
y_pred = pipeline.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print("MAE (lakhs):", mae)
print("R2:", r2)

# 7. Save model
joblib.dump(pipeline, MODEL_PATH)
print("Saved model to:", MODEL_PATH)


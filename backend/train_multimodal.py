# train_multimodal.py
import os
import math
import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score

from ml.image_embedder import get_image_embedding

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "merged_real_estate_dataset.csv")
MODEL_PATH = os.path.join(BASE_DIR, "ml", "multimodal_model.pkl")

LOCALITY_COORDS = {
    "Indiranagar": (12.9774, 77.6410),
    "Marathahalli": (12.9445, 77.7033),
    "HSR Layout": (12.9128, 77.6377),
    "Koramangala": (12.9279, 77.6284),
    "Whitefield": (12.9698, 77.7634),
}

def get_osm(lat, lng, z=16):
    lat_rad = math.radians(lat)
    n = 2 ** z
    x = int((lng + 180) / 360 * n)
    y = int((1 - math.log(math.tan(lat_rad) + 1 / math.cos(lat_rad)) / math.pi) / 2 * n)

    sat = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
    street = f"https://tile.openstreetmap.org/{z}/{x}/{y}.png"
    return sat, street

df = pd.read_csv(DATA_PATH)

# For each locality → compute embeddings ONCE
locality_cache = {}

for loc in df["locality"].unique():
    lat, lng = LOCALITY_COORDS.get(loc, (12.9716, 77.5946))
    sat_url, st_url = get_osm(lat, lng)

    print("Fetching:", loc)
    sat_emb = get_image_embedding(sat_url)
    st_emb = get_image_embedding(st_url)

    locality_cache[loc] = (sat_emb, st_emb)

# Add embeddings
sat_all = []
st_all = []

for loc in df["locality"]:
    sat_emb, st_emb = locality_cache[loc]
    sat_all.append(sat_emb)
    st_all.append(st_emb)

sat_all = np.array(sat_all)
st_all = np.array(st_all)

for i in range(1280): df[f"sat_{i}"] = sat_all[:, i]
for i in range(1280): df[f"street_{i}"] = st_all[:, i]

target = "price_lakhs"

tab = [
    "area_sqft", "bhk", "bath", "age_years",
    "power_reliability_score", "internet_speed_score",
    "water_supply_score", "greenery_score",
    "road_quality_score", "pollution_score",
    "noise_level_score", "num_schools_nearby",
    "num_hospitals_nearby", "num_parks_nearby",
    "metro_distance_km"
]

cat = ["property_type", "locality"]
emb = [f"sat_{i}" for i in range(1280)] + [f"street_{i}" for i in range(1280)]

X = df[tab + cat + emb]
y = df[target]

pre = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore"), cat)
], remainder="passthrough")

model = RandomForestRegressor(n_estimators=200, random_state=42)

pipe = Pipeline([
    ("pre", pre),
    ("model", model)
])

print("Training model...")
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
pipe.fit(Xtr, ytr)

pred = pipe.predict(Xte)
print("MAE:", mean_absolute_error(yte, pred))
print("R2:", r2_score(yte, pred))

joblib.dump(pipe, MODEL_PATH)
print("Model saved:", MODEL_PATH)


# main.py
from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import joblib
import os
import math
import requests
import numpy as np
from typing import Dict
from fastapi.middleware.cors import CORSMiddleware

# ---- Infra + embeddings imports ----
from .ml.image_embedder import get_image_embedding
from .ml.infra_extractor import (
    greenery_percent,
    building_density,
    road_quality_score,
    noise_level_score,
    water_availability,
    internet_quality,
    schools_nearby,
    hospitals_nearby,
    parks_nearby,
    create_heatmap_data_url
)

BASE = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE, "ml", "multimodal_model.pkl")
DATA_PATH = os.path.join(BASE, "data", "merged_real_estate_dataset.csv")

df = pd.read_csv(DATA_PATH)
model = joblib.load(MODEL_PATH)

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080","http://127.0.0.1:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Req(BaseModel):
    locality: str
    area_sqft: float
    bhk: int
    bath: int
    age_years: int
    property_type: str

COORDS = {
    "Indiranagar": (12.9774, 77.6410),
    "Marathahalli": (12.9445, 77.7033),
    "HSR Layout": (12.9128, 77.6377),
    "Koramangala": (12.9279, 77.6284),
    "Whitefield": (12.9698, 77.7634),
}

def get_tile_urls(lat, lon, z=16):
    lat_r = math.radians(lat)
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.log(math.tan(lat_r) + 1 / math.cos(lat_r)) / math.pi) / 2 * n)

    sat = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
    street = f"https://tile.openstreetmap.org/{z}/{x}/{y}.png"

    return sat, street

def get_ref(loc):
    row = df[df["locality"] == loc]
    return row.iloc[0] if not row.empty else df.iloc[0]

# -------------------------
# Explainability helpers
# -------------------------
def compute_feature_influences(model, base_row: pd.DataFrame, features: Dict[str, float]):
    """
    For each feature in 'features' dict, perturb it by +10% and measure price delta.
    Returns a dict: {feature: delta} where positive delta increases price.
    """
    influences = {}
    base_price = float(model.predict(base_row)[0])

    for feat, value in features.items():
        # only perturb numeric features
        try:
            val = float(value)
        except Exception:
            influences[feat] = 0.0
            continue

        # create a copy and perturb +10%
        row_up = base_row.copy()
        row_up[feat] = val * 1.10
        try:
            new_price = float(model.predict(row_up)[0])
            delta = round(new_price - base_price, 2)
            influences[feat] = delta
        except Exception:
            influences[feat] = 0.0

    return influences

def generate_textual_reasoning(influences: dict):
    """
    Simple natural-language reasoning from influence dict.
    Picks top positive and negative contributors.
    """
    # sort by absolute impact
    items = sorted(influences.items(), key=lambda x: x[1], reverse=True)
    positives = [k for k,v in items if v > 0][:3]
    negatives = [k for k,v in items if v < 0][:3]

    parts = []
    if positives:
        parts.append("Price increases due to " + ", ".join(positives))
    if negatives:
        parts.append("Price decreases due to " + ", ".join(negatives))
    if not parts:
        return "No single image-derived feature strongly influences price for this property."

    return ". ".join(parts) + "."

# -------------------------
# MAIN ENDPOINT
# -------------------------
@app.post("/estimate")
def estimate(r: Req):
    # coords
    lat, lng = COORDS.get(r.locality, (12.9716, 77.5946))

    # tile urls
    sat_url, st_url = get_tile_urls(lat, lng)

    # embeddings
    sat_emb = get_image_embedding(sat_url)
    st_emb = get_image_embedding(st_url)

    # image-based infra
    greenery = greenery_percent(sat_url)
    building = building_density(sat_url)
    road_q = road_quality_score(st_url)
    noise_q = noise_level_score(st_url)
    water_q = water_availability(sat_url)

    # keep OSM demo for now (can remove later)
    internet_q = internet_quality(r.locality)
    schools = schools_nearby(lat, lng)
    hospitals = hospitals_nearby(lat, lng)
    parks = parks_nearby(lat, lng)

    # Build ML input row using image-derived values
    row = {
        "area_sqft": r.area_sqft,
        "bhk": r.bhk,
        "bath": r.bath,
        "age_years": r.age_years,
        "greenery_score": greenery,
        "road_quality_score": road_q,
        "noise_level_score": noise_q,
        "water_supply_score": water_q,
        "pollution_score": noise_q,
        "internet_speed_score": internet_q,
        "num_schools_nearby": schools,
        "num_hospitals_nearby": hospitals,
        "num_parks_nearby": parks,
        "power_reliability_score": 8.5,
        "metro_distance_km": 2.0,
        "property_type": r.property_type,
        "locality": r.locality
    }

    for i in range(1280):
        row[f"sat_{i}"] = float(sat_emb[i])
        row[f"street_{i}"] = float(st_emb[i])

    df_in = pd.DataFrame([row])
    price = float(model.predict(df_in)[0])

    # ---------- Explainability ----------
    # features to test (image-derived only)
    features_to_test = {
        "greenery_score": greenery,
        "road_quality_score": road_q,
        "noise_level_score": noise_q,
        "water_supply_score": water_q,
        "building_density": building
    }

    influences = compute_feature_influences(model, df_in, features_to_test)
    textual_reasoning = generate_textual_reasoning(influences)

    # create heatmap data URL (may return None if segmentation/download failed)
    heatmap_data_url = create_heatmap_data_url(sat_url)

    return {
        "predicted_price_lakhs": round(price, 2),
        "images": {
            "satellite_url": sat_url,
            "street_url": st_url
        },
        "infra": {
            "greenery_percent": greenery,
            "building_density": building,
            "road_quality": road_q,
            "noise_level": noise_q,
            "water_availability": water_q,
            "internet_quality": internet_q,
            "schools_nearby": schools,
            "hospitals_nearby": hospitals,
            "parks_nearby": parks
        },
        "explainability": {
            "heatmap_data_url": heatmap_data_url,
            "feature_influences": influences,
            "textual_reasoning": textual_reasoning
        }
    }


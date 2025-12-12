import requests
import numpy as np
from io import BytesIO
from PIL import Image
import tensorflow as tf
from numpy.linalg import norm
from tensorflow.keras.applications.mobilenet_v2 import (
    MobileNetV2,
    preprocess_input
)
from tensorflow.keras.preprocessing.image import img_to_array

# -----------------------------
# Load MobileNetV2 model ONCE
# -----------------------------
mobilenet_model = MobileNetV2(
    weights="imagenet",
    include_top=False,
    pooling="avg",
    input_shape=(224, 224, 3)
)

# Cache to avoid recomputing embeddings repeatedly
_EMBED_CACHE = {}

def get_image_embedding(url: str):
    """
    Downloads image and returns 1280-d MobileNetV2 embedding.
    """
    if url in _EMBED_CACHE:
        return _EMBED_CACHE[url]

    try:
        r = requests.get(url, timeout=7)
        r.raise_for_status()
        img = Image.open(BytesIO(r.content)).convert("RGB")
        img = img.resize((224, 224))

        x = img_to_array(img)
        x = np.expand_dims(x, axis=0)
        x = preprocess_input(x)

        # Run through model
        feature = mobilenet_model.predict(x, verbose=0)[0]  # shape (1280,)

        _EMBED_CACHE[url] = feature
        return feature

    except Exception as e:
        print("Embedding failed:", e)
        zero = np.zeros(1280, dtype=float)
        _EMBED_CACHE[url] = zero
        return zero
        
        


def image_similarity(emb1, emb2):
    if emb1 is None or emb2 is None:
        return 0.0

    dot = np.dot(emb1, emb2)
    denom = (norm(emb1) * norm(emb2)) + 1e-10
    sim = dot / denom

    # Normalize to [0,1]
    return float(max(0, min(1, (sim + 1) / 2)))



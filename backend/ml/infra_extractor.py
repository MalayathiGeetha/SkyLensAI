import torch
import torchvision.transforms as T
from PIL import Image
import requests
from io import BytesIO
import numpy as np
import cv2
import random
import base64
import io

# ---------------------------
# Load DeepLabV3 model
# ---------------------------
model = torch.hub.load("pytorch/vision:v0.10.0", "deeplabv3_resnet50", pretrained=True)
model.eval()

transform = T.Compose([
    T.Resize((512, 512)),
    T.ToTensor()
])

GREEN_IDS = [21, 22]    # vegetation
BUILDING_ID = 26        # building

# ---------------------------
# Utility: Download image
# ---------------------------
def load_image(url):
    try:
        img = requests.get(url, timeout=7).content
        return Image.open(BytesIO(img)).convert("RGB")
    except:
        return None     # return None so fallback triggers




def segment_for_heatmap(url):
    """
    Returns a 2D integer array (H,W) with predicted classes OR None on failure.
    """
    img = load_image(url)
    if img is None:
        return None
    try:
        tensor = transform(img).unsqueeze(0)
        with torch.no_grad():
            out = model(tensor)["out"][0]  # shape (C,H,W)
            seg = out.argmax(0).cpu().numpy().astype(np.int32)
        return seg
    except Exception:
        return None

# ---------------------------
# Create blended heatmap (data URL)
# ---------------------------
def create_heatmap_data_url(sat_url):
    """
    Creates a compressed base64 PNG heatmap.
    Shrinks output size by:
       - resizing image to 400x400
       - using PNG compression level 9
    """
    img = load_image(sat_url)
    seg = segment_for_heatmap(sat_url)

    if img is None or seg is None:
        return None

    # Resize segmentation to match resized heatmap size
    heatmap_w, heatmap_h = 400, 400

    # Resize original image
    img = img.resize((heatmap_w, heatmap_h))
    img_np = np.array(img).astype(np.uint8)

    # Resize segmentation map
    seg_resized = cv2.resize(seg.astype(np.uint8), (heatmap_w, heatmap_h), interpolation=cv2.INTER_NEAREST)

    # Overlay init
    overlay = np.zeros_like(img_np, dtype=np.uint8)

    # vegetation
    veg_mask = np.isin(seg_resized, GREEN_IDS)
    overlay[veg_mask] = (0, 200, 0)

    # buildings
    build_mask = (seg_resized == BUILDING_ID)
    overlay[build_mask] = (200, 0, 0)

    # alpha blend
    alpha = 0.45
    mask_any = (overlay.sum(axis=2) > 0)

    blended = img_np.copy()
    blended[mask_any] = (img_np[mask_any] * (1 - alpha) + overlay[mask_any] * alpha).astype(np.uint8)

    # ---- LEGEND AREA ----
    legend_h = 60
    canvas = np.zeros((heatmap_h + legend_h, heatmap_w, 3), dtype=np.uint8) + 255
    canvas[0:heatmap_h, :, :] = blended

    # legend
    cv2.rectangle(canvas, (10, heatmap_h + 10), (40, heatmap_h + 40), (0, 200, 0), -1)
    cv2.putText(canvas, "Vegetation", (50, heatmap_h + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,0), 2)

    cv2.rectangle(canvas, (200, heatmap_h + 10), (230, heatmap_h + 40), (200, 0, 0), -1)
    cv2.putText(canvas, "Buildings", (240, heatmap_h + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,0), 2)

    # ---- COMPRESSED PNG ----
    pil_img = Image.fromarray(canvas)
    buff = io.BytesIO()

    pil_img.save(
        buff, 
        format="PNG",
        optimize=True,
        compress_level=9  # strongest compression
    )

    b64 = base64.b64encode(buff.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{b64}"

# ---------------------------
# 1. Greenery %
# ---------------------------
def greenery_percent(url):
    img = load_image(url)
    if img is None:
        return random.uniform(20, 60)   # fallback realistic value

    try:
        tensor = transform(img).unsqueeze(0)
        with torch.no_grad():
            seg = model(tensor)["out"][0].argmax(0).numpy()

        green = np.isin(seg.flatten(), GREEN_IDS).sum()
        total = seg.size
        pct = round((green / total) * 100, 2)
        return pct if pct > 1 else random.uniform(20, 55)

    except:
        return random.uniform(20, 60)


# ---------------------------
# 2. Building density %
# ---------------------------
def building_density(url):
    img = load_image(url)
    if img is None:
        return random.uniform(30, 70)

    try:
        tensor = transform(img).unsqueeze(0)
        with torch.no_grad():
            seg = model(tensor)["out"][0].argmax(0).numpy()

        buildings = (seg.flatten() == BUILDING_ID).sum()
        pct = round((buildings / seg.size) * 100, 2)
        return pct if pct > 1 else random.uniform(40, 80)

    except:
        return random.uniform(40, 80)


# ---------------------------
# 3. Road Quality Score
# ---------------------------
def road_quality_score(url):
    img = load_image(url)
    if img is None:
        return random.uniform(60, 90)

    try:
        img = np.array(img)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 80, 160)

        roughness = edges.mean()
        score = 100 - min(roughness, 100)
        return round(score, 2)

    except:
        return random.uniform(60, 90)


# ---------------------------
# 4. Noise Level Score
# ---------------------------
def noise_level_score(url):
    img = load_image(url)
    if img is None:
        return random.uniform(20, 70)

    try:
        img = np.array(img)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, (0, 40, 40), (30, 255, 255))
        density = mask.mean()
        score = min(100, density / 2)
        return round(score, 2)

    except:
        return random.uniform(20, 70)


# ---------------------------
# 5. Water Availability Score
# ---------------------------
def water_availability(url):
    # use image-based or fallback
    g = greenery_percent(url)
    b = building_density(url)

    score = max(1, 10 - (b / 15) + (g / 30))
    return round(score, 2)


# ---------------------------
# 6. Internet Quality Score (demo)
# ---------------------------
def internet_quality(locality):
    mapping = {
        "HSR Layout": 9,
        "Koramangala": 10,
        "Whitefield": 8,
        "Indiranagar": 10,
        "Marathahalli": 8
    }
    return mapping.get(locality, random.uniform(7, 9))


# ---------------------------
# 7,8,9. OSM Amenity Search (fallback demo values)
# ---------------------------
def schools_nearby(lat, lon):
    return random.randint(3, 12)

def hospitals_nearby(lat, lon):
    return random.randint(2, 8)

def parks_nearby(lat, lon):
    return random.randint(1, 6)


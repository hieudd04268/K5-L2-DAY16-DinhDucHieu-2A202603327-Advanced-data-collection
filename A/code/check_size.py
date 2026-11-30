from pathlib import Path
from PIL import Image
import csv

# Cau hinh
DATA = Path("data/pedestrian")
SPLIT = "valid"
PERSON_ID = 0

IMAGES = DATA / SPLIT / "images"
LABELS = DATA / SPLIT / "labels"

THRESHOLDS = [16, 32, 48, 64, 96, 128]

if not IMAGES.is_dir() or not LABELS.is_dir():
    raise FileNotFoundError("Kiem tra lai thu muc dataset")

image_files = sorted(
    p for p in IMAGES.iterdir()
    if p.suffix.lower() in [".jpg", ".jpeg", ".png"]
)

box_counts = {t: 0 for t in THRESHOLDS}
image_counts = {t: 0 for t in THRESHOLDS}

all_heights = []
small_images = []
missing = 0

for img_path in image_files:

    label_path = LABELS / (img_path.stem + ".txt")

    if not label_path.exists():
        missing += 1
        continue

    with Image.open(img_path) as img:
        width, height = img.size

    heights = []

    for line in label_path.read_text(
        encoding="utf-8-sig"
    ).splitlines():

        if not line.strip():
            continue

        values = line.split()

        if len(values) != 5:
            raise ValueError(
                f"Invalid YOLO label: {label_path}"
            )

        cls, x, y, w, h = map(float, values)

        if cls != PERSON_ID:
            continue

        height_px = h * height

        heights.append(height_px)
        all_heights.append(height_px)

    for t in THRESHOLDS:
        count = sum(h < t for h in heights)

        box_counts[t] += count
        image_counts[t] += int(count > 0)

    small_count = sum(h < 32 for h in heights)

    if small_count > 0:
        small_images.append({
            "image": img_path.name,
            "small_persons": small_count,
            "min_height_px": round(min(heights), 2)
        })

print("\n=== DATASET SIZE ANALYSIS ===")
print("Split:", SPLIT)
print("Total images:", len(image_files))
print("Total pedestrians:", len(all_heights))
print("Missing labels:", missing)

if all_heights:
    print("Min height:", round(min(all_heights), 2))
    print("Max height:", round(max(all_heights), 2))
    print(
        "Mean height:",
        round(sum(all_heights) / len(all_heights), 2)
    )

print("\n=== SIZE DISTRIBUTION ===")

for t in THRESHOLDS:
    print(
        f"< {t:3} px: "
        f"{box_counts[t]} pedestrians | "
        f"{image_counts[t]} images"
    )

print("\n=== SMALL PEDESTRIAN CHECK ===")

if image_files:
    rate = image_counts[32] / len(image_files) * 100
    print(f"Small pedestrian image rate: {rate:.2f}%")

if box_counts[32] == 0:
    print("WARNING: No pedestrians under 32 px.")
else:
    print("Found pedestrians under 32 px.")

with open(
    "small_pedestrians_dev.csv",
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=[
            "image",
            "small_persons",
            "min_height_px"
        ]
    )

    writer.writeheader()
    writer.writerows(small_images)

print("\nSaved: small_pedestrians_dev.csv")
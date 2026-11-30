import json
from pathlib import Path

predictions = json.loads(
    Path("locked/predictions_full.json").read_text(
        encoding="utf-8"
    )
)

labels = Path("data/pedestrian/train/labels")

thresholds = [16, 32, 48, 64, 96, 128]

box_counts = {t: 0 for t in thresholds}
image_counts = {t: 0 for t in thresholds}

heights = []
missing = 0

for p in predictions:
    label = labels / Path(
        p["sample_id"]
    ).with_suffix(".txt")

    if not label.exists():
        missing += 1
        continue

    image_heights = []

    for line in label.read_text(
        encoding="utf-8-sig"
    ).splitlines():

        if not line.strip():
            continue

        values = line.split()

        if len(values) != 5:
            raise ValueError(
                f"Invalid label: {label}"
            )

        cls, x, y, w, h = map(float, values)

        if cls != 0:
            continue

        height_px = h * p["height"]

        heights.append(height_px)
        image_heights.append(height_px)

    for t in thresholds:
        count = sum(h < t for h in image_heights)
        box_counts[t] += count
        image_counts[t] += int(count > 0)

print("Total pool images:", len(predictions))
print("Total pedestrians:", len(heights))
print("Missing label files:", missing)

if heights:
    print("Min height:", round(min(heights), 2))
    print("Max height:", round(max(heights), 2))
    print(
        "Mean height:",
        round(sum(heights) / len(heights), 2)
    )

print("\n=== SIZE DISTRIBUTION ===")

for t in thresholds:
    print(
        f"< {t:3} px: "
        f"{box_counts[t]} pedestrians | "
        f"{image_counts[t]} images"
    )
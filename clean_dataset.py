import os
import shutil

BASE_DIR = "dataset"

# keywords to identify correct images (important for mixed datasets like sugarcane)
FILTER_KEYWORDS = {
    "cotton": ["cotton"],
    "rice": ["rice"],
    "wheat": ["wheat"],
    "jowar": ["jowar", "sorghum"],
    "sugarcane": ["sugarcane", "cane"]
}

for crop in os.listdir(BASE_DIR):
    crop_path = os.path.join(BASE_DIR, crop)

    if not os.path.isdir(crop_path):
        continue

    print(f"\n🔍 Cleaning {crop}...")

    valid_keywords = FILTER_KEYWORDS.get(crop.lower(), [])

    count = 0

    for root, dirs, files in os.walk(crop_path):
        for file in files:
            if file.lower().endswith((".jpg", ".jpeg", ".png")):

                src = os.path.join(root, file)

                # ✅ FILTER (important for sugarcane dataset)
                if valid_keywords:
                    if not any(k in file.lower() for k in valid_keywords):
                        continue

                dst = os.path.join(crop_path, f"{crop}_{count}.jpg")

                if src != dst:
                    shutil.copy(src, dst)
                    count += 1

    print(f"✅ {crop}: {count} images ready")

print("\n🔥 DATASET CLEANED SUCCESSFULLY!")
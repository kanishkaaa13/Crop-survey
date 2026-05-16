import kagglehub
import shutil
import os

BASE_DIR = "dataset"

os.makedirs(BASE_DIR, exist_ok=True)

datasets = {
    "cotton": "dhamur/cotton-plant-disease",
    "rice": "muratkokludataset/rice-image-dataset",
    "wheat": "muratkokludataset/durum-wheat-dataset",
    "jowar": "devanshujoshi01/jowar-images-dataset",
    "sugarcane": "mdwaquarazam/agricultural-crops-image-classification"
}

for crop, ds in datasets.items():
    print(f"⬇ Downloading {crop}...")
    
    path = kagglehub.dataset_download(ds)
    
    dest = os.path.join(BASE_DIR, crop)
    os.makedirs(dest, exist_ok=True)

    # Copy all images into your dataset folder
    for root, dirs, files in os.walk(path):
        for file in files:
            if file.lower().endswith((".jpg", ".jpeg", ".png")):
                src = os.path.join(root, file)
                dst = os.path.join(dest, file)
                shutil.copy(src, dst)

    print(f"✅ {crop} done")

print("\n🔥 ALL DATASETS READY!")
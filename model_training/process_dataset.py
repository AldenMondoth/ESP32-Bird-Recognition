from pathlib import Path
from PIL import Image

RAW_DIR = Path("dataset/train/raw")
PROCESSED_DIR = Path("dataset/train/processed")

CROP_BOX = (80, 0, 560, 480)
TARGET_SIZE = (128, 128)

valid_extensions = {".jpg", ".jpeg", ".png"}
image_paths = [p for p in RAW_DIR.rglob("*") if p.suffix.lower() in valid_extensions]

for idx, img_path in enumerate(image_paths):

    rel_path = img_path.relative_to(RAW_DIR)
    out_path = PROCESSED_DIR / rel_path
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(img_path) as img:
        gray_img = img.convert


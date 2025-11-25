import json
import base64
import pandas as pd
from tqdm import tqdm
from PIL import Image, ImageOps, ImageEnhance, ImageFilter
import random
from io import BytesIO

INPUT_JSONL = "../data/maze_visual_dataset.jsonl"
OUTPUT_PARQUET = "../data/maze_visual_dataset.parquet"
NUM_AUGMENTATIONS = 3  # number of augmented versions per image

def augment_image(image_path):
    """Apply visually distinct augmentations to an image."""
    img = Image.open(image_path)

    # Random horizontal flip
    if random.random() > 0.5:
        img = ImageOps.mirror(img)

    #  Random rotation 
    angle = random.uniform(180,-180)
    img = img.rotate(angle)


    w, h = img.size
    scale = random.uniform(0.9, 1.0)  # 90–100% crop
    left = random.uniform(0, w * (1 - scale))
    top = random.uniform(0, h * (1 - scale))
    img = img.crop((left, top, left + w * scale, top + h * scale)).resize((w, h))

   
    enhancer = ImageEnhance.Brightness(img)
    img = enhancer.enhance(random.uniform(0.7, 1.3))

    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(random.uniform(0.3, 2.4))

    enhancer = ImageEnhance.Color(img)
    img = enhancer.enhance(random.uniform(0.1, 2.7))

    if random.random() > 0.5:
        img = img.filter(ImageFilter.GaussianBlur(radius=random.uniform(0, 2)))

    return img

def encode_pil_image(img):
    """Convert PIL image to base64 string."""
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

def convert_jsonl_to_parquet():
    rows = []

    # Load JSONL data
    with open(INPUT_JSONL, "r") as f:
        data = [json.loads(line) for line in f if line.strip()]

    for entry in tqdm(data, desc="Embedding images into Parquet"):
        # 1. Original image repeated for all questions
        original_img = Image.open(entry["image_path"])
        rows.append({
            "image": encode_pil_image(original_img),
            "question": entry["question"],
            "answer": entry["answer"],
        })

        # 2. Augmented images repeated for all questions
        for _ in range(NUM_AUGMENTATIONS):
            aug_img = augment_image(entry["image_path"])
            rows.append({
                "image": encode_pil_image(aug_img),
                "question": entry["question"],
                "answer": entry["answer"],
            })

    # Save to Parquet
    df = pd.DataFrame(rows)
    df.to_parquet(OUTPUT_PARQUET, engine="pyarrow")
    print(f"Parquet saved to {OUTPUT_PARQUET}, total rows: {len(df)}")

if __name__ == "__main__":
    convert_jsonl_to_parquet()

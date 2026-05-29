"""Generate simple test images for the OCR API.

Creates three images in `uploads/test-data/`:
 - doc_clear_seal.png: clear text + circular seal
 - doc_no_seal.png: clear text, no seal
 - doc_blurry.png: blurred version of the clear image

Run:
    python generate_test_data.py

Then upload with curl (example):
    curl -F "file=@uploads/test-data/doc_clear_seal.png" http://localhost:8000/verify
"""

import os
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np


OUT_DIR = os.path.join("uploads", "test-data")
os.makedirs(OUT_DIR, exist_ok=True)


def create_base_doc(path: str, name: str = "JOHN DOE"):
    w, h = 1200, 800
    img = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(img)

    # Use default font (portable)
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None

    # Draw some header text
    draw.text((80, 60), "Land Document", fill="black", font=font)
    draw.text((80, 140), f"Name: {name}", fill="black", font=font)
    draw.text((80, 200), "ID: 123456789", fill="black", font=font)

    img.save(path)


def add_seal(path_in: str, path_out: str):
    img = Image.open(path_in).convert("RGBA")
    w, h = img.size

    seal_size = 180
    seal = Image.new("RGBA", (seal_size, seal_size), (255, 0, 0, 0))
    sd = ImageDraw.Draw(seal)
    sd.ellipse((0, 0, seal_size - 1, seal_size - 1), fill=(200, 30, 30, 255))
    sd.ellipse((12, 12, seal_size - 12, seal_size - 12), fill=(0, 0, 0, 0))
    sd.text((seal_size//4, seal_size//3), "SEAL", fill=(255,255,255,255))

    # Paste onto bottom-right
    img.paste(seal, (w - seal_size - 80, h - seal_size - 80), seal)
    img.convert("RGB").save(path_out)


def make_blurry(path_in: str, path_out: str):
    img = cv2.imread(path_in)
    if img is None:
        return
    blurred = cv2.GaussianBlur(img, (21, 21), 0)
    cv2.imwrite(path_out, blurred)


def main():
    clear_path = os.path.join(OUT_DIR, "doc_clear_seal.png")
    no_seal_path = os.path.join(OUT_DIR, "doc_no_seal.png")
    blurry_path = os.path.join(OUT_DIR, "doc_blurry.png")

    create_base_doc(clear_path, name="ALICE SAMPLE")
    # create a copy without a seal
    create_base_doc(no_seal_path, name="BOB SAMPLE")

    # add seal to clear_path output
    add_seal(clear_path, clear_path)

    # make blurry version from clear
    make_blurry(clear_path, blurry_path)

    print("Generated test images in:", OUT_DIR)


if __name__ == "__main__":
    main()

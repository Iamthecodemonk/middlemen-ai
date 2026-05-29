import os
import shutil
from typing import List, Dict, Any

from fastapi import FastAPI, UploadFile, File, HTTPException
from paddleocr import PaddleOCR
import cv2
import numpy as np

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="land-ai: OCR + Rule-Based Verification")

ocr = PaddleOCR(use_angle_cls=True, lang="en")


def save_upload_file(upload_file: UploadFile, destination: str) -> None:
	with open(destination, "wb") as buffer:
		shutil.copyfileobj(upload_file.file, buffer)


def extract_text(filepath: str) -> List[Dict[str, Any]]:
	try:
		result = ocr.ocr(filepath)
	except Exception:
		return []

	extracted: List[Dict[str, Any]] = []
	if isinstance(result, list):
		for page in result:
			if isinstance(page, list):
				for line in page:
					try:
						text = line[1][0]
						conf = float(line[1][1])
					except Exception:
						text = str(line)
						conf = 0.0
					extracted.append({"text": text, "confidence": conf})
			else:
				extracted.append({"text": str(page), "confidence": 0.0})
	else:
		extracted.append({"text": str(result), "confidence": 0.0})

	return extracted


def detect_blur(filepath: str) -> Dict[str, Any]:
	img = cv2.imread(filepath)
	if img is None:
		return {"score": 0.0, "is_blurry": False}
	gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
	fm = cv2.Laplacian(gray, cv2.CV_64F).var()
	is_blurry = fm < 100.0
	return {"score": float(fm), "is_blurry": bool(is_blurry)}


def detect_seal(filepath: str) -> Dict[str, Any]:
	img = cv2.imread(filepath)
	if img is None:
		return {"seal_present": False, "circles": 0}
	gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
	gray = cv2.medianBlur(gray, 5)

	circles = cv2.HoughCircles(
		gray,
		cv2.HOUGH_GRADIENT,
		dp=1.2,
		minDist=50,
		param1=50,
		param2=30,
		minRadius=15,
		maxRadius=200,
	)

	if circles is not None:
		count = circles.shape[1]
		return {"seal_present": True, "circles": int(count)}
	else:
		return {"seal_present": False, "circles": 0}


@app.post("/verify")
async def verify(file: UploadFile = File(...)):
	if not file.filename:
		raise HTTPException(status_code=400, detail="No filename provided")

	dest_path = os.path.join(UPLOAD_DIR, file.filename)
	save_upload_file(file, dest_path)

	ocr_lines = extract_text(dest_path)
	blur = detect_blur(dest_path)
	seal = detect_seal(dest_path)

	full_text = "\n".join([l.get("text", "") for l in ocr_lines])

	response = {
		"filename": file.filename,
		"text_lines": ocr_lines,
		"full_text": full_text,
		"blur": blur,
		"seal": seal,
	}

	return response

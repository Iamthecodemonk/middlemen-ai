# Testing the OCR API

1. Generate test images (creates `uploads/test-data/`):

```bash
python generate_test_data.py
```

2. Start the API (from project root):

```bash
# activate your conda env
conda activate landverify
pip install -r requirements.txt
uvicorn main:app --reload
```

3. Upload a test image using curl:

```bash
curl -F "file=@uploads/test-data/doc_clear_seal.png" http://localhost:8000/verify
curl -F "file=@uploads/test-data/doc_no_seal.png" http://localhost:8000/verify
curl -F "file=@uploads/test-data/doc_blurry.png" http://localhost:8000/verify
```

The endpoint will return JSON with `text_lines`, `full_text`, `blur`, and `seal` detection results.

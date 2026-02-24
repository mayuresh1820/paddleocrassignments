import os

# MUST BE SET BEFORE importing paddleocr
os.environ["FLAGS_use_mkldnn"] = "0"
os.environ["FLAGS_use_oneDNN"] = "0"
os.environ["CPU_NUM"] = "4"

from pdf2image import convert_from_path
from paddleocr import PaddleOCR
import pandas as pd
import json

# ---------------- CONFIG ----------------
PDF_PATH = r"C:\Users\visl2441\workspace\Paddleprac\masterdoc\vashi2.pdf"
OUTPUT_DIR = "pdf_images"
EXCEL_OUTPUT = "first_page_extracted.xlsx"
# ----------------------------------------

print("Current Working Directory:", os.getcwd())
print("PDF exists:", os.path.exists(PDF_PATH))

os.makedirs(OUTPUT_DIR, exist_ok=True)

try:
    # 1️⃣ Convert first page of PDF to image
    images = convert_from_path(PDF_PATH, dpi=150, first_page=1, last_page=1)
    image_path = os.path.join(OUTPUT_DIR, "page_1.png")
    images[0].save(image_path, "PNG")
    print("✅ Saved first page image:", image_path)

    # 2️⃣ Initialize PaddleOCR
    print("Initializing OCR engine...")
    ocr = PaddleOCR(
        lang="en",
        use_doc_orientation_classify=False,
        use_textline_orientation=False,
        enable_mkldnn=False
    )

    # 3️⃣ Run OCR
    print("Running OCR on first page...")
    result = ocr.predict(image_path)

    # DEBUG: Uncomment below to inspect raw structure if anything breaks
    # print(json.dumps(result, default=str, indent=2))

    extracted_data = []

    if not result:
        print("⚠️ No OCR result found.")
    else:
        for res in result:
            # ---- PaddleOCR v3 / PaddleX-based API ----
            if isinstance(res, dict):
                texts   = res.get("rec_texts", [])
                scores  = res.get("rec_scores", [])

                # Fallback: some builds use 'text' / 'score' keys
                if not texts:
                    texts  = res.get("text", [])
                    scores = res.get("score", [])

                for text, confidence in zip(texts, scores):
                    print(f"{text}  ({round(float(confidence), 4)})")
                    extracted_data.append({
                        "text":       text,
                        "confidence": round(float(confidence), 4)
                    })

            # ---- PaddleOCR v2 legacy API (list of lines) ----
            elif isinstance(res, list):
                for line in res:
                    # line = [bbox, (text, score)]
                    if isinstance(line, list) and len(line) == 2:
                        text_info = line[1]
                        if isinstance(text_info, (list, tuple)) and len(text_info) == 2:
                            text, confidence = text_info
                            print(f"{text}  ({round(float(confidence), 4)})")
                            extracted_data.append({
                                "text":       text,
                                "confidence": round(float(confidence), 4)
                            })
                        elif isinstance(text_info, str):
                            print(f"{text_info}")
                            extracted_data.append({
                                "text":       text_info,
                                "confidence": None
                            })

    # 4️⃣ Save to Excel
    if extracted_data:
        df = pd.DataFrame(extracted_data)
        df.to_excel(EXCEL_OUTPUT, index=False)
        print(f"\n✅ Excel saved: {EXCEL_OUTPUT}")
        print(f"   Total lines extracted: {len(extracted_data)}")
    else:
        print("⚠️ Nothing to save — no text was extracted.")

except Exception as e:
    import traceback
    print("❌ Error occurred:")
    traceback.print_exc()
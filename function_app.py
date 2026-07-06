import os
os.environ["FLAGS_use_mkldnn"] = "0"
os.environ["PADDLE_DISABLE_MKLDNN"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import json
import logging
import tempfile
from pathlib import Path

import fitz  # PyMuPDF
import azure.functions as func
from paddleocr import PaddleOCR

app = func.FunctionApp()

# Load OCR model only once
_PIPELINE = None


def get_pipeline():
    global _PIPELINE

    if _PIPELINE is None:
        logging.info("[MODEL] Loading PP-OCRv6 Tiny...")

        _PIPELINE = PaddleOCR(
            ocr_version="PP-OCRv6",
            text_detection_model_name="PP-OCRv6_tiny_det",
            text_recognition_model_name="PP-OCRv6_tiny_rec",
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False,
            device="cpu",
        )

        logging.info("[MODEL] PP-OCRv6 Tiny Loaded Successfully.")

    return _PIPELINE


@app.blob_trigger(
    arg_name="inputblob",
    path="vehicle-ocr-response/input/{name}",
    connection="AzureWebJobsStorage",
)
@app.blob_output(
    arg_name="outputblob",
    path="vehicle-ocr-response/output/{name}.json",
    connection="AzureWebJobsStorage",
)
def ocr_blob_trigger(inputblob: func.InputStream, outputblob: func.Out[str]):

    blob_name = inputblob.name.split("/")[-1]
    logging.info(f"[OCR] Processing: {blob_name}")

    if not blob_name.lower().endswith(".pdf"):
        logging.info("[OCR] Not a PDF. Skipping.")
        return

    pdf_bytes = inputblob.read()

    all_pages = []

    with tempfile.TemporaryDirectory() as tmp_dir:

        tmp_path = Path(tmp_dir)

        doc = fitz.open(stream=pdf_bytes, filetype="pdf")

        # Render PDF at 200 DPI
        matrix = fitz.Matrix(200 / 72, 200 / 72)

        pipeline = get_pipeline()

        for page_index in range(len(doc)):

            page = doc[page_index]

            image_path = tmp_path / f"page-{page_index + 1:04d}.jpg"

            page.get_pixmap(matrix=matrix).save(str(image_path))

            logging.info(f"[OCR] Page {page_index + 1}")

            results = pipeline.predict(str(image_path))

            rec_texts = []

            if results:
                result = results[0]

                rec_texts = [
                    str(text)
                    for text in result.get("rec_texts", [])
                ]

            all_pages.append(
                {
                    "page": page_index + 1,
                    "rec_texts": rec_texts,
                }
            )

        doc.close()

    output_json = {
        "document": blob_name,
        "pages": all_pages,
    }

    outputblob.set(
        json.dumps(
            output_json,
            indent=2,
            ensure_ascii=False,
        )
    )

    logging.info(
        f"[OCR] Completed: {len(all_pages)} page(s) processed."
    )
#!/usr/bin/env python3
"""Render selected PDF pages and extract Arabic text with Tesseract."""
import argparse
from pathlib import Path

import pypdfium2 as pdfium
import pytesseract
from PIL import Image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf")
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=0, help="Inclusive; 0 means final page")
    parser.add_argument("--output", default="ocr-output")
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    if not pdf_path.is_file():
        raise SystemExit(f"PDF not found: {pdf_path}")

    doc = pdfium.PdfDocument(str(pdf_path))
    total = len(doc)
    start = max(1, args.start)
    end = total if args.end == 0 else min(args.end, total)
    if start > end:
        raise SystemExit(f"Invalid page range: {start}-{end}; PDF has {total} pages")

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / "README.txt").write_text(
        f"Source: {pdf_path.name}\nPDF pages: {total}\nProcessed pages: {start}-{end}\n"
        "OCR output is unreviewed and is NOT diacritized. Verify against page images.\n",
        encoding="utf-8",
    )

    for page_number in range(start, end + 1):
        page = doc[page_number - 1]
        bitmap = page.render(scale=2.5)
        image = bitmap.to_pil().convert("RGB")
        text = pytesseract.image_to_string(
            image, lang="ara", config="--oem 1 --psm 3"
        )
        (out / f"page-{page_number:04d}.txt").write_text(text, encoding="utf-8")
        print(f"Processed page {page_number}/{end}", flush=True)


if __name__ == "__main__":
    main()

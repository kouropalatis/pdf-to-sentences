from __future__ import annotations

import io
import os
import re
import xml.etree.ElementTree as ET

import nltk
import pdfplumber
import requests
from fastapi import FastAPI, File, UploadFile

try:
    nltk.data.find("tokenizers/punkt_tab")
except LookupError:
    nltk.download("punkt_tab", quiet=True)

GROBID_URL = os.environ.get("GROBID_URL", "http://localhost:8070")

app = FastAPI()


def grobid_is_available() -> bool:
    try:
        r = requests.get(f"{GROBID_URL}/api/isalive", timeout=3)
        return r.status_code == 200
    except Exception:
        return False


def extract_sentences_with_grobid(pdf_bytes: bytes) -> list[str]:
    url = f"{GROBID_URL}/api/processFulltextDocument"
    files = {"input": ("document.pdf", pdf_bytes, "application/pdf")}
    data = {"segmentSentences": "1"}
    response = requests.post(url, files=files, data=data, timeout=120)

    if response.status_code != 200:
        raise RuntimeError(f"GROBID error {response.status_code}: {response.text[:500]}")

    tei_xml = response.text
    ns = {"tei": "http://www.tei-c.org/ns/1.0"}
    root = ET.fromstring(tei_xml)
    body = root.find(".//tei:body", ns)

    if body is None:
        return []

    sentences = []
    for s_tag in body.iter(f"{{{ns['tei']}}}s"):
        text = "".join(s_tag.itertext()).strip()
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"(https?://\S*?)\s+", r"\1.", text)
        if text and not text.isdigit():
            sentences.append(text)

    return sentences


def extract_text_with_pdfplumber(pdf_bytes: bytes) -> str:
    texts = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                texts.append(page_text)
    return "\n".join(texts)


def split_into_sentences(text: str) -> list[str]:
    cleaned = text.replace("\n", " ")
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    sentences = nltk.sent_tokenize(cleaned)
    return [s.strip() for s in sentences if s.strip() and not s.strip().isdigit()]


@app.post("/v1/extract-sentences")
async def extract_sentences(pdf_file: UploadFile = File(...)):
    pdf_bytes = await pdf_file.read()

    sentences = []
    if grobid_is_available():
        sentences = extract_sentences_with_grobid(pdf_bytes)

    if not sentences:
        text = extract_text_with_pdfplumber(pdf_bytes)
        sentences = split_into_sentences(text)

    return {"sentences": sentences}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="[IP_ADDRESS]", port=8000)
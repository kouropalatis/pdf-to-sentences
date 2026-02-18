# PDF to Sentences

A REST-based web service that extracts sentences from PDF files using GROBID and pdfplumber. Built with FastAPI and containerized with Docker Compose. Developed for the DTU NLP Special Course.

## How It Works

1. You upload a PDF to the `/v1/extract-sentences` endpoint
2. The service sends it to **GROBID** (a PDF extraction tool optimized for academic papers)
3. If GROBID is unavailable, it falls back to **pdfplumber**
4. The extracted text is split into sentences and returned as JSON

## Quick Start (Docker)

Make sure you have Docker installed, then:

```bash
git clone https://github.com/kouropalatis/pdf-to-sentences.git
cd pdf-to-sentences
docker compose up --build
```

> **Note:** GROBID takes 1-3 minutes to start up — wait until you see it's ready in the logs.

The service will be available at `http://localhost:8000`.

## Usage

```bash
curl -F pdf_file=@your_file.pdf http://localhost:8000/v1/extract-sentences
```

Response:
```json
{
  "sentences": [
    "This is the first sentence.",
    "Here is another one."
  ]
}
```

## Running Without Docker

```bash
pip install -r requirements.txt
docker run --rm --init -p 8070:8070 grobid/grobid:0.8.1   # start GROBID
python -m uvicorn main:app --host 0.0.0.0 --port 8000      # start the service
```

## Testing

```bash
pytest test_main.py -v
```

## Frontend Test App

The teacher-provided `app.py` frontend can be used to test the service visually:

```bash
python -m uvicorn app:app --host 0.0.0.0 --port 8001
```

Then open `http://localhost:8001` in your browser.

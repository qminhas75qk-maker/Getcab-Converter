# GetCab File Converter
Mobile-friendly PWA: PDF ⇄ Word ⇄ Excel. Files are processed in a temp folder and deleted right after each conversion (nothing is stored).

**Stack:** FastAPI (Python) + LibreOffice + pdf2docx/pdfplumber/openpyxl/python-docx; plain HTML/JS front end served by the same app.

## Run locally (needs Docker)
    docker build -t getcab . && docker run -p 8080:8080 getcab
Open http://localhost:8080

## Deploy free (Render)
1. Push this repo to GitHub. 2. render.com → New → Blueprint (or Web Service, Docker) → pick the repo, plan Free.
3. Open the URL it gives you. On Android Chrome: menu → *Add to Home screen*.
Free plan sleeps after ~15 min idle; first open then takes ~1 min.

## Settings
`MAX_MB` env var changes the upload limit (default 20).

## Known limits
PDF→Word/Excel is best-effort: works well on text PDFs, not on scanned (image-only) PDFs. Complex layouts may shift.
Word↔Excel conversions move tables/text, not full formatting.

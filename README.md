# Automated Resume Parser

Full-stack resume parsing and candidate search system built with **Python (spaCy, PDFPlumber, python-docx)**, **Flask**, and **PostgreSQL**.

## Features

- **Multi-Format Extraction (`parser/text_extractor.py`)**:
  - **PDF**: Column-aware text extraction using `pdfplumber` (preserves reading order on two-column and sidebar resumes, normalizes ligatures, strips null bytes, and detects image-only PDFs).
  - **DOCX**: Extracts paragraphs, headers, footers, and tables (deduplicating merged cells) via `python-docx`.
  - **TXT**: Automatic multi-encoding fallback (`UTF-8`, `CP1252`, `Latin-1`).
- **NLP Parsing & Categorization (`parser/resume_parser.py`)**:
  - Extracts candidate **name**, **email**, **phone**, **location**, **LinkedIn/GitHub URLs**, and **summary**.
  - Matches and categorizes technical and domain **skills** via `spaCy` `PhraseMatcher` + strict token-boundary patterns (avoiding false positives on short tokens like `C`, `R`, `Go`).
  - Parses structured **education** records (degree, field of study, institution, years, GPA) and **experience** blocks with overlap-aware years-of-experience calculation.
  - Auto-classifies candidates into primary role categories (e.g., *Backend Engineering*, *Data Science & ML*, *Full-Stack Development*, *DevOps & Cloud*).
- **Searchable PostgreSQL Database (`db/schema.sql`, `db/repository.py`)**:
  - Normalized tables (`candidates`, `skills`, `candidate_skills`, `educations`, `experiences`) with `TSVECTOR` + GIN full-text search index.
  - Combined full-text keyword search (`websearch_to_tsquery` + `ts_rank`) and faceted filtering by category, skills, education/degree, and minimum experience.
  - SHA-256 deduplication so identical resumes are not inserted twice.
- **Web UI & REST API**:
  - Drag-and-drop batch upload, inline edit/verification, one-click NLP re-parse, original file download, and CSV export.
  - Zero demo/seed data: starts clean and stores only real uploaded resumes.

## Setup

### 1. Python Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. PostgreSQL Database

Create a PostgreSQL database (for example `resume_parser`), copy `.env.example` to `.env`, and set `DATABASE_URL`:

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/resume_parser
```

The Flask app automatically applies `db/schema.sql` on startup.

### 3. Run the Application

```powershell
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

### 4. Run Tests

```powershell
pytest -v
```

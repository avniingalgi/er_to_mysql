# ER Diagram → MySQL Schema (MVP)

A working MVP that converts a **simple ER diagram image** (rectangles with text) into a **MySQL schema**.

- **Frontend**: Vite + React + Tailwind (upload image, preview extracted JSON + SQL, download `.sql`)
- **Backend**: FastAPI + OpenCV + pytesseract
  - Detects **rectangular boxes** as entities
  - OCRs text inside each box
  - Parses attributes (comma/newline separated)
  - **Primary key logic**: `id` or `<entity>_id` if present; otherwise auto‑creates `<entity>_id INT AUTO_INCREMENT`
  - **Relationships**: attributes ending with `_id` that match another entity name become FKs

> Note: This is an MVP: diamonds/ellipses/crow’s feet etc. are not required. If your ER uses diamonds/ellipses/lines, place attribute names **inside the entity rectangle** for this MVP, e.g. `Student\nid, name, email, department_id`.

## Prereqs

- Python 3.10+
- Tesseract OCR installed and on PATH
  - Windows: https://github.com/UB-Mannheim/tesseract/wiki
  - macOS: `brew install tesseract`
  - Linux: `sudo apt-get install tesseract-ocr`
- Node 18+ (for frontend)

## Backend quickstart

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate ; macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

## Frontend quickstart

```bash
cd frontend
npm i
npm run dev
```

Open http://localhost:5173, upload an ER image (PNG/JPG). You’ll see extracted **JSON** and **SQL**; click **Download .sql**.

## ER image format the MVP expects

- Each **entity** is a **rectangle** with text inside.
- **First line** = Entity name (e.g., `Student`).
- **Following lines** = Attributes separated by comma or newline (e.g., `id, name, email, department_id`).

## Example

```
Student
id, name, email, department_id

Department
id, name
```

Produces MySQL DDL:

```sql
CREATE TABLE Department (
  department_id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(255)
);

CREATE TABLE Student (
  student_id INT PRIMARY KEY AUTO_INCREMENT,
  id INT,
  name VARCHAR(255),
  email VARCHAR(255),
  department_id INT,
  CONSTRAINT fk_student_department_id FOREIGN KEY (department_id) REFERENCES Department(department_id)
);
```

## Notes

- OCR quality depends on image clarity. Prefer high‑contrast images.
- You can extend `schema_extractor.py` to add diamonds/ellipses/line detection and cardinality parsing.
- See inline comments in code for extension points.

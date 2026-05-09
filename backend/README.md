# Backend - AI Resume Analyzer

## Overview

This backend is built with FastAPI for the AI-powered resume analysis system. It provides a stable RESTful API for:

- health check
- PDF resume upload and parsing
- resume detail retrieval
- resume summary retrieval
- JD analysis and resume-job matching
- cache-backed repeated request acceleration

## Project Structure

```text
backend/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── schemas/
│   ├── routers/
│   ├── services/
│   ├── utils/
│   └── tests/
├── requirements.txt
└── start.sh
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Run Locally

```bash
uvicorn app.main:app --reload
```

Open Swagger docs:

- [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## CORS Configuration

The backend supports frontend cross-origin access.

- By default, development mode allows all origins.
- You can configure allowed origins via environment variable `CORS_ORIGINS`.
- Multiple origins should be separated by commas.

Example:

```powershell
$env:CORS_ORIGINS="http://localhost:3000,http://127.0.0.1:5173"
uvicorn app.main:app --reload
```

## API Endpoints

### 1. Health Check

```http
GET /health
```

Response:

```json
{
  "status": "ok"
}
```

### 2. Upload Resume PDF

```http
POST /api/resumes/upload
Content-Type: multipart/form-data
```

Form field:

- `file`: PDF file

Example with `curl`:

```bash
curl -X POST "http://127.0.0.1:8000/api/resumes/upload" \
  -F "file=@./sample_resume.pdf"
```

Success response fields include:

- `resume_id`
- `filename`
- `file_sha256`
- `parse_result`
- `key_info`
- `cache_hit`
- `message`

### 3. Query Resume Detail

```http
GET /api/resumes/{resume_id}
```

Example:

```bash
curl "http://127.0.0.1:8000/api/resumes/your_resume_id"
```

### 4. Query Resume Summary

```http
GET /api/resumes/{resume_id}/summary
```

This endpoint is useful for frontend list pages or quick preview cards.

### 5. Match Resume with Job Description

```http
POST /api/resumes/{resume_id}/match
Content-Type: application/json
```

Request body:

```json
{
  "job_description": "招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL。"
}
```

Example with `curl`:

```bash
curl -X POST "http://127.0.0.1:8000/api/resumes/your_resume_id/match" \
  -H "Content-Type: application/json" \
  -d '{"job_description":"招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL。"}'
```

## PowerShell Chinese JSON Recommendation

PowerShell sometimes handles quoting differently. For Chinese JD testing, prefer one of these methods.

### Method 1: Use `Invoke-RestMethod` with `ConvertTo-Json`

```powershell
$body = @{
  job_description = "招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL。"
} | ConvertTo-Json -Depth 5

Invoke-RestMethod \
  -Uri "http://127.0.0.1:8000/api/resumes/your_resume_id/match" \
  -Method Post \
  -ContentType "application/json; charset=utf-8" \
  -Body $body
```

### Method 2: Save JSON file as UTF-8 and post it

```powershell
@'
{
  "job_description": "招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL。"
}
'@ | Set-Content -Path .\jd.json -Encoding utf8

Invoke-RestMethod \
  -Uri "http://127.0.0.1:8000/api/resumes/your_resume_id/match" \
  -Method Post \
  -ContentType "application/json; charset=utf-8" \
  -Body (Get-Content .\jd.json -Raw)
```

## Common Errors

### Only PDF files are supported

Occurs when uploading a non-PDF file.

### Uploaded file is empty

Occurs when the uploaded file has zero bytes.

### Failed to parse PDF file

Occurs when the file extension is `.pdf` but the content is corrupted or not a valid PDF.

### Resume not found

Occurs when `resume_id` does not exist in current storage.

### job_description must not be empty

Occurs when match request body is missing `job_description` or it only contains whitespace.

### Internal server error

Unexpected server-side exception. Internal stack traces are not exposed through the API.

## Run Tests

Run all backend tests:

```bash
pytest app/tests -q
```

Run only integration and error handling tests:

```bash
pytest app/tests/test_integration.py app/tests/test_error_handling.py -q
```

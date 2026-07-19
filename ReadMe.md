# AI Assistant Backend - Google Drive Integration

This project demonstrates how to connect a FastAPI backend with Google Drive using OAuth 2.0 and the Google Drive API.

## Features

- Google OAuth Authentication
- Connect to Google Drive
- List Google Drive files
- FastAPI REST API
- Ready for AI Assistant integration

---

## Tech Stack

- Python 3.11+
- FastAPI
- Google Drive API
- Google OAuth 2.0

---

## Project Structure

```
.
├── app
│   ├── main.py
│   ├── routes
│   │   └── drive.py
│   └── services
│       └── drive_service.py
│
├── credentials.json
├── token.json
├── requirements.txt
└── README.md
```

---

## Installation

Clone the repository

```bash
git clone <repository-url>
cd ai-assistant-backend
```

Create a virtual environment

Windows

```bash
python -m venv .venv
```

Activate it

```bash
source .venv/Scripts/activate
```

Mac/Linux

```bash
source .venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Google Cloud Setup

### 1. Create a Google Cloud Project

Create a project from the Google Cloud Console.

### 2. Enable Google Drive API

Enable:

- Google Drive API

### 3. Configure OAuth Consent Screen

- External
- Add yourself as a Test User

### 4. Create OAuth Client

Create an OAuth Client ID

Application Type:

```
Desktop App
```

### 5. Create credentials.json

Create a file named

```
credentials.json
```

Example:

```json
{
  "installed": {
    "client_id": "YOUR_CLIENT_ID",
    "client_secret": "YOUR_CLIENT_SECRET",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "redirect_uris": [
      "http://localhost"
    ]
  }
}
```

---

## Running the Project

Start the FastAPI server

```bash
uvicorn app.main:app --reload
```

Swagger UI

```
http://127.0.0.1:8000/docs
```

---

## Authentication

The first time you access the Drive endpoint:

- Browser opens automatically
- Login with Google
- Grant permissions

A new file named

```
token.json
```

will be created automatically.

Future requests will reuse this token.

---

## API

### List Files

```
GET /drive/files
```

Example Response

```json
[
  {
    "id": "1abc...",
    "name": "Resume.pdf",
    "mimeType": "application/pdf"
  }
]
```

---

## Future Enhancements

- Download files
- Read PDFs
- Read DOCX
- Read Google Docs
- Read Google Sheets
- Upload files
- Delete files
- AI-powered document summarization
- RAG support
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from dotenv import load_dotenv
import os

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

# Optional: restrict listing to a specific folder.
# Set DRIVE_FOLDER_ID in your .env file to the target folder's ID.
# Leave it unset to list files from the entire Drive.
DRIVE_FOLDER_ID = os.getenv("DRIVE_FOLDER_ID")


def get_drive_service():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            "credentials.json",
            SCOPES
        )
        creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("drive", "v3", credentials=creds)


def list_files():
    service = get_drive_service()

    # Build query: optionally restrict to a folder
    query = "trashed = false"
    if DRIVE_FOLDER_ID:
        query += f" and '{DRIVE_FOLDER_ID}' in parents"

    results = service.files().list(
        q=query,
        pageSize=100,
        fields="files(id,name,mimeType,webViewLink,webContentLink)"
    ).execute()

    all_files = results.get("files", [])

    # Deduplicate by name — keep only the first occurrence
    seen: set[str] = set()
    unique_files = []
    for f in all_files:
        name = f.get("name", "")
        if name not in seen:
            seen.add(name)
            unique_files.append(f)

    return unique_files
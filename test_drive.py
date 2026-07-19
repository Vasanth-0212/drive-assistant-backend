from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

flow = InstalledAppFlow.from_client_secrets_file(
    "credentials.json",
    SCOPES
)

creds = flow.run_local_server(port=0)

service = build("drive", "v3", credentials=creds)

results = service.files().list(
    pageSize=10,
    fields="files(id, name)"
).execute()

items = results.get("files", [])

if not items:
    print("No files found.")
else:
    print("\nFiles:")
    for item in items:
        print(f"{item['name']} ({item['id']})")
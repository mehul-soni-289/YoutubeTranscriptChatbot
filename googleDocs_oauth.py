import os
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# --- CONFIGURATION ---
SCOPES = ['https://www.googleapis.com/auth/documents']
CREDENTIALS_FILE = 'credentials.json'  # OAuth2 credentials
TOKEN_FILE = 'token.pickle'

def get_docs_service():
    """
    Authenticates with Google using OAuth2 and returns a Docs API service object.
    """
    creds = None

    # Load token if exists
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)

    # If no valid creds, authenticate again
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Token refresh failed: {e}")
                creds = None

        if not creds:
            if not os.path.exists(CREDENTIALS_FILE):
                print(f"Error: '{CREDENTIALS_FILE}' not found.")
                print("Please download OAuth2 credentials from Google Cloud Console.")
                return None

            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)

            with open(TOKEN_FILE, 'wb') as token:
                pickle.dump(creds, token)
                print(f"Authentication token saved to {TOKEN_FILE}")

    try:
        service = build('docs', 'v1', credentials=creds)
        return service
    except HttpError as err:
        print(f"An error occurred building the service: {err}")
        return None

def append_to_doc(service, document_id, heading, content):
    """
    Appends a formatted heading and content to the end of a Google Doc.
    """
    try:
        # Get current end of document
        document = service.documents().get(documentId=document_id).execute()
        end_index = document.get('body').get('content')[-1].get('endIndex') - 1

        # Non-breaking space if content is empty
        if not content:
            content = "\u00A0"

        heading_text = f"{heading}\n"
        content_text = f"{content}\n\n"

        # Insert both heading and content at the end
        requests = [
            {
                'insertText': {
                    'location': {'index': end_index},
                    'text': heading_text + content_text
                }
            },
            {
                'updateParagraphStyle': {
                    'range': {
                        'startIndex': end_index,
                        'endIndex': end_index + len(heading_text) - 1
                    },
                    'paragraphStyle': {'namedStyleType': 'HEADING_1'},
                    'fields': 'namedStyleType'
                }
            },
            {
                'updateParagraphStyle': {
                    'range': {
                        'startIndex': end_index + len(heading_text),
                        'endIndex': end_index + len(heading_text + content_text) - 1
                    },
                    'paragraphStyle': {'namedStyleType': 'NORMAL_TEXT'},
                    'fields': 'namedStyleType'
                }
            }
        ]

        service.documents().batchUpdate(
            documentId=document_id, body={'requests': requests}
        ).execute()

        print(f"Appended heading: '{heading}'")

    except HttpError as err:
        print(f"HTTP error: {err}")
    except Exception as e:
        print(f"Unexpected error: {e}")

def create_doc_with_summary(service, title, transcription, summary):
    """
    Creates a new Google Doc, fills it with a title, transcript, and summary.
    """
    try:
        # Create document
        doc_body = {'title': title}
        document = service.documents().create(body=doc_body).execute()

        document_id = document.get('documentId')
        document_url = f"https://docs.google.com/document/d/{document_id}/"
        print(f"New document created: {document_url}")

        # Append content
        append_to_doc(service, document_id, "Title", title)
        append_to_doc(service, document_id, "Transcript", transcription)
        append_to_doc(service, document_id, "Summary", summary)
        return document_url

    except HttpError as err:
        print(f"HTTP Error: {err}")
        print("Try deleting 'token.pickle' and re-run for re-authentication.")
        return None
    except Exception as e:
        print(f"Unexpected Error: {e}")
        return None

def create_document(title, transcript, summary):
    service = get_docs_service()
    if not service:
        return None
    url = create_doc_with_summary(service, title=title, transcription=transcript, summary=summary)
    if url:
        print(f"Document URL: {url}")
        return url
    return None

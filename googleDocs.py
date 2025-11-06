import os
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# --- CONFIGURATION ---
SCOPES = ['https://www.googleapis.com/auth/documents']
CREDENTIALS_FILE = 'key.json'  # Changed from 'credentials.json' to 'key.json'
TOKEN_FILE = 'token.pickle'


# --- AUTHENTICATION ---

def get_docs_service():
    """
    Authenticates with Google using service account credentials and returns a Docs API service object.
    """
    try:
        from google.oauth2 import service_account
        
        # Load service account credentials
        if not os.path.exists(CREDENTIALS_FILE):
            print(f"Error: '{CREDENTIALS_FILE}' not found.")
            print("Make sure your service account key file is in the project root.")
            return None
        
        credentials = service_account.Credentials.from_service_account_file(
            CREDENTIALS_FILE, scopes=SCOPES
        )
        
        service = build('docs', 'v1', credentials=credentials)
        return service
        
    except Exception as e:
        print(f"Authentication error: {e}")
        return None


# --- HELPER METHOD ---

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


# --- CREATE NEW DOCUMENT ---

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


# --- MAIN EXECUTION ---

def create_document(title , transcript , summary):
    service = get_docs_service()
    if not service:
        return None
    url = create_doc_with_summary(service, title=title, transcription=transcript, summary=summary)
    if url:
        print(f"Document URL: {url}")
        return url
    return None



#!/usr/bin/env python3
"""
Google Drive File Uploader
Based on Google Developer Knowledge for Drive API v3 in Python.

This script authenticates with Google Drive using OAuth 2.0 (InstalledAppFlow)
and uploads a specified file to Google Drive.
"""

import argparse
import os
import mimetypes
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

# If modifying these scopes, delete the file token.json.
# 'https://www.googleapis.com/auth/drive.file' permits uploading new files and
# managing files created by this application.
SCOPES = ["https://www.googleapis.com/auth/drive.file"]


def authenticate():
    """
    Authenticates the user and returns the credentials.
    First tries to load saved credentials from 'token.json'.
    If not valid/available, initiates OAuth flow using 'credentials.json'.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first time.
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired credentials...")
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Error refreshing credentials: {e}")
                creds = None

        if not creds:
            if not os.path.exists("credentials.json"):
                raise FileNotFoundError(
                    "Missing 'credentials.json' file.\n"
                    "Please download OAuth 2.0 Desktop credentials from the Google Cloud Console "
                    "and save them as 'credentials.json' in this directory.\n"
                    "Refer to the README for instructions."
                )
            print("Initiating local server OAuth flow...")
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
        with open("token.json", "w") as token:
            token.write(creds.to_json())
            print("Credentials saved to token.json")

    return creds


def upload_file(file_path, drive_filename=None, folder_id=None):
    """
    Uploads a file to Google Drive.

    :param file_path: Path to the local file to upload.
    :param drive_filename: Optional custom name for the file in Google Drive.
    :param folder_id: Optional ID of the parent folder in Google Drive.
    :return: The ID of the uploaded file, or None if failed.
    """
    if not os.path.exists(file_path):
        print(f"Error: Local file '{file_path}' does not exist.")
        return None

    # Get local filename if drive_filename is not specified
    filename = drive_filename or os.path.basename(file_path)

    # Guess the MIME type
    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type:
        mime_type = "application/octet-stream"

    print(f"File to upload: {file_path}")
    print(f"Detected MIME type: {mime_type}")
    print(f"Target Google Drive Name: {filename}")

    try:
        creds = authenticate()
        service = build("drive", "v3", credentials=creds)

        # Prepare file metadata
        file_metadata = {"name": filename}
        if folder_id:
            file_metadata["parents"] = [folder_id]

        # Initialize media upload
        media = MediaFileUpload(file_path, mimetype=mime_type, resumable=True)

        print("Uploading file... Please wait.")
        # Perform upload
        file = (
            service.files()
            .create(body=file_metadata, media_body=media, fields="id, name, webViewLink")
            .execute()
        )

        print("\n=== Upload Successful ===")
        print(f"File Name: {file.get('name')}")
        print(f"File ID: {file.get('id')}")
        print(f"Web View Link: {file.get('webViewLink')}")
        return file.get("id")

    except HttpError as error:
        print(f"\nAn API error occurred: {error}")
        return None
    except FileNotFoundError as e:
        print(f"\nConfiguration Error: {e}")
        return None
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(
        description="Upload a local file to Google Drive using Drive API v3."
    )
    parser.add_argument("file", help="Path to the local file to upload")
    parser.add_argument(
        "--name",
        help="Optional custom filename for the uploaded file in Google Drive",
        default=None,
    )
    parser.add_argument(
        "--folder",
        help="Optional Google Drive parent folder ID to upload the file into",
        default=None,
    )

    args = parser.parse_args()

    upload_file(args.file, drive_filename=args.name, folder_id=args.folder)


if __name__ == "__main__":
    main()

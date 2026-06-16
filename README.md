# Google Drive File Uploader (Python)

This script allows you to upload files to Google Drive using the Google Drive API v3 and OAuth 2.0 user credentials.

## Prerequisites

Before running the script, you need to set up a Google Cloud Project and obtain OAuth client credentials.

### 1. Enable the Google Drive API
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project or select an existing one.
3. Search for "Google Drive API" in the API library and click **Enable**.

### 2. Configure the OAuth Consent Screen
1. In the left navigation, click on **APIs & Services** > **OAuth consent screen**.
2. Select **External** (or **Internal** if using a Google Workspace account) and click **Create**.
3. Fill in the required fields (App Name, User Support Email, Developer Contact Email).
4. For Scopes, add or ensure you allow `https://www.googleapis.com/auth/drive.file`.
5. Under **Test users**, add your own Google email address (the one you plan to upload files to).

### 3. Create OAuth 2.0 Credentials
1. Go to **APIs & Services** > **Credentials**.
2. Click **+ Create Credentials** and select **OAuth client ID**.
3. Choose **Desktop app** as the Application Type.
4. Name the credentials (e.g., "Drive Upload CLI") and click **Create**.
5. Download the JSON file containing your credentials, rename it to `credentials.json`, and place it in the same directory as the script.

## Installation

Install the required Google client libraries:

```bash
pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

## Usage

Run the script from your terminal:

```bash
python upload_to_drive.py <path_to_local_file>
```

### Options

* **Custom Remote Filename**: Specify a different name for the file when stored on Google Drive using `--name`.
  ```bash
  python upload_to_drive.py my_document.pdf --name "Q3_Report.pdf"
  ```

* **Upload to a Specific Folder**: Upload the file directly into a Google Drive folder using `--folder` followed by the Folder ID.
  ```bash
  python upload_to_drive.py image.jpg --folder 1A2b3C4d5E6fG7hI8jK9lM
  ```

## How it Works

1. **Authentication**:
   - The script checks for `token.json` (which contains saved user credentials).
   - If not found or expired, it searches for `credentials.json` and opens a browser window for you to log in and authorize the app.
   - Once authorized, it creates `token.json` so you do not need to log in again on subsequent runs.
2. **MIME Type Auto-Detection**: It automatically determines the appropriate MIME type for the file (e.g., `image/jpeg` or `application/pdf`).
3. **Upload**: It performs a resumable upload which is reliable even for larger files.

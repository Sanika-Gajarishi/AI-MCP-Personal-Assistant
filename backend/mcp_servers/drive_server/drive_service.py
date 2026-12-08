
from io import BytesIO

from pypdf import PdfReader
from googleapiclient.http import MediaIoBaseDownload

from backend.mcp_servers.drive_server.auth import get_drive_service


class GoogleDriveService:
    """Handles communication with the Google Drive API."""

    def __init__(self):
        self.service = get_drive_service()

    def search_files(self, query: str = "", max_results: int = 10):
        """Search for files in Google Drive by name."""

        if not 1 <= max_results <= 50:
            raise ValueError("max_results must be between 1 and 50.")

        if not query.strip():
            raise ValueError("Search query cannot be empty.")

        # Escape single quotes in the search query
        escaped_query = query.replace("\\", "\\\\").replace("'", "\\'")

        response = (
            self.service.files()
            .list(
                q=f"name contains '{escaped_query}' and trashed = false",
                pageSize=max_results,
                fields="files(id, name, mimeType, modifiedTime, webViewLink)"
            )
            .execute()
        )

        return response.get("files", [])

    def get_file_details(self, file_id: str):
        """Retrieve metadata for a specific Drive file."""

        if not file_id.strip():
            raise ValueError("file_id cannot be empty.")

        return (
            self.service.files()
            .get(
                fileId=file_id,
                fields="id, name, mimeType, size, modifiedTime, webViewLink"
            )
            .execute()
        )

    def read_file(self, file_id: str):
        """Read text content from supported Google Drive files."""

        if not file_id.strip():
            raise ValueError("file_id cannot be empty.")

        # Retrieve file metadata
        metadata = (
            self.service.files()
            .get(
                fileId=file_id,
                fields="id, name, mimeType, size"
            )
            .execute()
        )

        file_name = metadata["name"]
        mime_type = metadata["mimeType"]

        # Check file size (10 MB maximum)
        file_size = int(metadata.get("size", 0))

        if file_size > 10 * 1024 * 1024:
            raise ValueError(
                "File is too large. Maximum supported size is 10 MB."
            )

        # Google Docs: export as plain text
        if mime_type == "application/vnd.google-apps.document":

            content = (
                self.service.files()
                .export(
                    fileId=file_id,
                    mimeType="text/plain"
                )
                .execute()
            )

            text_content = content.decode(
                "utf-8",
                errors="replace"
            )

        else:
            # Download regular Drive files
            file_buffer = BytesIO()
            request = self.service.files().get_media(fileId=file_id)
            downloader = MediaIoBaseDownload(
                file_buffer,
                request
            )
            done = False

            while not done:
                _, done = downloader.next_chunk()

            file_content = file_buffer.getvalue()

            # Extract PDF text
            if mime_type == "application/pdf":
                if not file_content.startswith(b"%PDF-"):
                    preview = file_content[:1000].decode(
                        "utf-8",
                        errors="replace"
                    )
                    raise ValueError(
                        "Google Drive did not return valid PDF data. "
                        f"Response preview: {preview}"
                    )

                pdf = PdfReader(BytesIO(file_content))

                text_content = "\n".join(
                    page.extract_text() or ""
                    for page in pdf.pages
                )

            # Read plain text files
            elif mime_type.startswith("text/"):

                text_content = file_content.decode(
                    "utf-8",
                    errors="replace"
                )

            else:
                raise ValueError(
                    f"Unsupported file type: {mime_type}"
                )

        return {
            "file_id": file_id,
            "file_name": file_name,
            "mime_type": mime_type,
            "content": text_content
        }

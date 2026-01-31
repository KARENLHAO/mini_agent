import os
import sqlite3
import uuid

NAME = "read_text_preview"
DESCRIPTION = "Read a cached inline preview for a file by conversation_id and file_id."
INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "conversation_id": {"type": "string"},
        "file_id": {"type": "string"},
    },
    "required": ["conversation_id", "file_id"],
}


def run(args: dict):
    trace_id = str(uuid.uuid4())
    conversation_id = args.get("conversation_id")
    file_id = args.get("file_id")
    if not conversation_id or not file_id:
        return {
            "ok": False,
            "data": None,
            "error": {"code": "INVALID_INPUT", "message": "conversation_id and file_id required"},
            "trace_id": trace_id,
        }

    db_path = os.getenv("SQLITE_PATH", "./data/sqlite/app.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute(
            """
            SELECT f.file_id, f.name, f.mime, f.size_bytes, f.preview_status,
                   f.text_line_count, f.preview_line_count, f.preview_char_count,
                   f.preview_text
            FROM files f
            JOIN conversation_files cf ON f.file_id = cf.file_id
            WHERE cf.conversation_id = ? AND f.file_id = ?
            """,
            (conversation_id, file_id),
        ).fetchone()
    finally:
        conn.close()

    if not row:
        return {
            "ok": False,
            "data": None,
            "error": {"code": "FILE_NOT_FOUND", "message": "file not found in conversation"},
            "trace_id": trace_id,
        }

    preview = {
        "status": row["preview_status"],
        "line_count": row["text_line_count"],
        "preview_line_count": row["preview_line_count"],
        "preview_char_count": row["preview_char_count"],
    }
    if row["preview_status"] == "inline":
        preview["content"] = row["preview_text"] or ""

    download_url = f"/api/conversations/{conversation_id}/files/{file_id}/download"
    return {
        "ok": True,
        "data": {
            "file_id": row["file_id"],
            "name": row["name"],
            "mime": row["mime"],
            "size_bytes": row["size_bytes"],
            "download_url": download_url,
            "preview": preview,
        },
        "error": None,
        "trace_id": trace_id,
    }

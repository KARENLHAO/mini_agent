-- File indexing tables
CREATE TABLE IF NOT EXISTS files (
  file_id TEXT PRIMARY KEY,
  owner_user_id TEXT,
  name TEXT,
  mime TEXT,
  size_bytes INTEGER,
  sha256 TEXT,
  storage_uri TEXT,
  preview_status TEXT DEFAULT 'none',
  text_line_count INTEGER,
  preview_line_count INTEGER,
  preview_char_count INTEGER,
  preview_text TEXT,
  created_at TEXT
);

CREATE TABLE IF NOT EXISTS conversation_files (
  conversation_id TEXT,
  file_id TEXT,
  role TEXT,
  tool_name TEXT,
  created_at TEXT,
  UNIQUE(conversation_id, file_id)
);

CREATE TABLE IF NOT EXISTS message_attachments (
  message_id TEXT,
  file_id TEXT,
  created_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_conversation_files_conv_created
  ON conversation_files (conversation_id, created_at);

CREATE INDEX IF NOT EXISTS idx_message_attachments_msg
  ON message_attachments (message_id);

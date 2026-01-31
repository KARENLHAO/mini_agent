

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR/mini-agent-backend"
export PYTHONPATH=./src
export SQLITE_PATH=./data/sqlite_user/app.db
mkdir -p ./data/sqlite_user
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

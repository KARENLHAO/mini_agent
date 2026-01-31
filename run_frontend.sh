

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR/mini-agent-web"
pnpm dev --host 0.0.0.0 --port 5173

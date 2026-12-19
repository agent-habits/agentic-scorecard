"""Container Entrypoint running Scoring API (:8780) + Command Center Portal (:8765)."""

from __future__ import annotations

import os
import sys
import threading
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR / "src" / "python") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard.portfolio_portal import create_portal_server  # noqa: E402
from agentic_scorecard.score_store import resolve_db_path  # noqa: E402
from agentic_scorecard.service_api import create_scoring_api_server  # noqa: E402


def main() -> int:
    target_dir = Path(os.environ.get("REPO_SCORE_TARGET_DIR") or "/workspace/target").resolve()
    if not target_dir.is_dir():
        target_dir = ROOT_DIR
    db_path = resolve_db_path(os.environ.get("REPO_SCORE_DB_PATH") or "/data/scoring-db/scores.db")
    api_port = int(os.environ.get("API_PORT") or "8780")
    portal_port = int(os.environ.get("PORTAL_PORT") or "8765")

    api_srv = create_scoring_api_server(db_path=db_path, host="0.0.0.0", port=api_port)
    threading.Thread(target=api_srv.serve_forever, daemon=True).start()
    print(f"[scoring-service] API listening on 0.0.0.0:{api_port} (db={db_path})")

    portal_srv = create_portal_server([target_dir], host="0.0.0.0", port=portal_port)
    print(f"[scoring-service] Command Center Portal listening on 0.0.0.0:{portal_port} (target={target_dir})")
    try:
        portal_srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        portal_srv.shutdown()
        portal_srv.server_close()
        api_srv.shutdown()
        api_srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

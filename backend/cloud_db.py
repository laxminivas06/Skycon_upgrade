"""
Atomic SQLite WAL persistence layer for SKYCON PythonAnywhere Cloud Relay.

Replaces process-local locks and raw JSON files so multiple WSGI workers share a
serializable, race-free command queue, mission upload state machine, and telemetry
snapshot store.
"""

from __future__ import annotations

import json
import logging
import os
import sqlite3
import threading
import time
import uuid
from contextlib import contextmanager
from typing import Any, Dict, Iterator, List, Optional

logger = logging.getLogger("skycon.cloud_db")

_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_CLOUD_DB_PATH = os.path.join(_REPO_ROOT, "data", "skycon_cloud.db")

SAFETY_COMMANDS = frozenset({"RTL", "LAND", "DISARM", "SET_MODE", "EMERGENCY_RTL"})
NO_RETRY_COMMANDS = frozenset({"EXECUTE_MISSION", "ARM", "TAKEOFF"})

PENDING_TTL_SECONDS: Dict[str, float] = {
    "EXECUTE_MISSION": 15.0,
    "UPLOAD_MISSION": 30.0,
    "RTL": 20.0,
    "LAND": 20.0,
    "DISARM": 20.0,
    "SET_MODE": 20.0,
    "EMERGENCY_RTL": 20.0,
}

UPLOAD_CLAIMED_TIMEOUT_SECONDS = 45.0
DEFAULT_CLAIMED_TIMEOUT_SECONDS = 20.0
TELEMETRY_STALE_SECONDS = 5.0


def new_cmd_id(now: Optional[float] = None) -> str:
    ts_ms = int((now if now is not None else time.time()) * 1000)
    return f"CMD_{ts_ms}_{uuid.uuid4().hex[:6]}"


def new_upload_id(now: Optional[float] = None) -> str:
    ts_ms = int((now if now is not None else time.time()) * 1000)
    return f"UPL_{ts_ms}_{uuid.uuid4().hex[:6]}"


def command_priority(cmd_type: str) -> int:
    return 1 if str(cmd_type).upper() in SAFETY_COMMANDS else 10


class CloudDatabase:
    """Thread-safe and multi-process-safe SQLite WAL command & telemetry store."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        self._explicit_path = db_path
        self._lock = threading.RLock()
        self._initialized_paths: set[str] = set()

    def get_db_path(self) -> str:
        if self._explicit_path:
            return os.path.abspath(self._explicit_path)
        env_path = os.environ.get("SKYCON_CLOUD_DB_PATH")
        return os.path.abspath(env_path) if env_path else DEFAULT_CLOUD_DB_PATH

    def reset_db_path(self, db_path: Optional[str] = None) -> str:
        """Configures or re-resolves the SQLite database path (primarily for tests)."""
        with self._lock:
            self._explicit_path = db_path
            resolved = self.get_db_path()
            self._initialized_paths.discard(resolved)
        self.ensure_initialized()
        return resolved

    def _open_connection(self, db_path: str) -> sqlite3.Connection:
        parent = os.path.dirname(db_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        conn = sqlite3.connect(
            db_path,
            timeout=10.0,
            isolation_level=None,
            check_same_thread=False,
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA busy_timeout=5000;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def _init_schema(self, conn: sqlite3.Connection) -> None:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS commands (
                cmd_id TEXT PRIMARY KEY,
                cmd_type TEXT NOT NULL,
                priority INTEGER NOT NULL DEFAULT 10,
                payload_json TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at REAL NOT NULL,
                claimed_at REAL,
                completed_at REAL,
                result_json TEXT,
                error_message TEXT
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS mission_uploads (
                upload_id TEXT PRIMARY KEY,
                cmd_id TEXT NOT NULL,
                mission_type TEXT NOT NULL,
                expected_count INTEGER NOT NULL,
                verified_count INTEGER NOT NULL DEFAULT 0,
                takeoff_alt REAL NOT NULL,
                first_wp_seq INTEGER NOT NULL DEFAULT 2,
                status TEXT NOT NULL,
                mission_payload_json TEXT NOT NULL,
                error_message TEXT,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS telemetry_state (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                payload_json TEXT NOT NULL,
                updated_at REAL NOT NULL
            );
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_commands_claim ON commands(status, priority, created_at);"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_mission_uploads_cmd ON mission_uploads(cmd_id);"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_mission_uploads_recent ON mission_uploads(created_at DESC);"
        )

    def ensure_initialized(self) -> None:
        db_path = self.get_db_path()
        if db_path in self._initialized_paths:
            return
        with self._lock:
            if db_path in self._initialized_paths:
                return
            last_err: Optional[Exception] = None
            for attempt in range(8):
                conn = None
                try:
                    conn = self._open_connection(db_path)
                    conn.execute("BEGIN IMMEDIATE;")
                    try:
                        self._init_schema(conn)
                        conn.execute("COMMIT;")
                    except Exception:
                        conn.execute("ROLLBACK;")
                        raise
                    self._initialized_paths.add(db_path)
                    return
                except sqlite3.OperationalError as exc:
                    last_err = exc
                    msg = str(exc).lower()
                    if "locked" in msg or "busy" in msg:
                        time.sleep(0.02 * (attempt + 1))
                        continue
                    raise
                finally:
                    if conn is not None:
                        conn.close()
            if last_err is not None:
                raise last_err

    @contextmanager
    def _read_conn(self) -> Iterator[sqlite3.Connection]:
        self.ensure_initialized()
        db_path = self.get_db_path()
        conn = self._open_connection(db_path)
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def _immediate_tx(self) -> Iterator[sqlite3.Connection]:
        self.ensure_initialized()
        db_path = self.get_db_path()
        last_err: Optional[Exception] = None
        conn: Optional[sqlite3.Connection] = None
        for attempt in range(8):
            try:
                conn = self._open_connection(db_path)
                conn.execute("BEGIN IMMEDIATE;")
                break
            except sqlite3.OperationalError as exc:
                if conn is not None:
                    conn.close()
                    conn = None
                last_err = exc
                msg = str(exc).lower()
                if "locked" in msg or "busy" in msg:
                    time.sleep(0.02 * (attempt + 1))
                    continue
                raise
        if conn is None:
            raise last_err or sqlite3.OperationalError("Could not acquire SQLite IMMEDIATE lock")

        try:
            yield conn
            conn.execute("COMMIT;")
        except Exception:
            try:
                conn.execute("ROLLBACK;")
            except sqlite3.Error:
                pass
            raise
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # Telemetry State
    # ------------------------------------------------------------------

    def save_telemetry(self, payload: Dict[str, Any], updated_at: Optional[float] = None) -> float:
        now = float(updated_at if updated_at is not None else time.time())
        serialized = json.dumps(payload, separators=(",", ":"))
        with self._immediate_tx() as conn:
            conn.execute(
                """
                INSERT INTO telemetry_state (id, payload_json, updated_at)
                VALUES (1, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    payload_json = excluded.payload_json,
                    updated_at = excluded.updated_at;
                """,
                (serialized, now),
            )
        return now

    def get_latest_telemetry(self, now: Optional[float] = None) -> Dict[str, Any]:
        check_now = float(now if now is not None else time.time())
        with self._read_conn() as conn:
            row = conn.execute(
                "SELECT payload_json, updated_at FROM telemetry_state WHERE id = 1;"
            ).fetchone()
        if not row:
            return {
                "exists": False,
                "payload": None,
                "updated_at": None,
                "telemetry_age_sec": None,
                "link_alive": False,
            }
        updated_at = float(row["updated_at"])
        age_sec = max(0.0, check_now - updated_at)
        try:
            payload = json.loads(row["payload_json"])
        except Exception:
            payload = {}
        return {
            "exists": True,
            "payload": payload,
            "updated_at": updated_at,
            "telemetry_age_sec": round(age_sec, 3),
            "link_alive": age_sec <= TELEMETRY_STALE_SECONDS,
        }

    # ------------------------------------------------------------------
    # Command Queue & Mission Upload Creation
    # ------------------------------------------------------------------

    def queue_command(
        self,
        cmd_type: str,
        payload: Optional[Dict[str, Any]] = None,
        priority: Optional[int] = None,
        cmd_id: Optional[str] = None,
        created_at: Optional[float] = None,
    ) -> Dict[str, Any]:
        now = float(created_at if created_at is not None else time.time())
        norm_type = str(cmd_type).upper()
        resolved_priority = int(priority) if priority is not None else command_priority(norm_type)
        resolved_id = cmd_id or new_cmd_id(now)
        payload_dict = dict(payload or {})
        payload_json = json.dumps(payload_dict, separators=(",", ":"))

        with self._immediate_tx() as conn:
            conn.execute(
                """
                INSERT INTO commands (
                    cmd_id, cmd_type, priority, payload_json, status, created_at
                ) VALUES (?, ?, ?, ?, 'PENDING', ?);
                """,
                (resolved_id, norm_type, resolved_priority, payload_json, now),
            )

        return {
            "cmd_id": resolved_id,
            "cmd_type": norm_type,
            "priority": resolved_priority,
            "payload": payload_dict,
            "status": "PENDING",
            "created_at": now,
        }

    def create_mission_upload_and_command(
        self,
        mission_type: str,
        items: List[Dict[str, Any]],
        takeoff_alt: float,
        first_wp_seq: int = 2,
        upload_id: Optional[str] = None,
        cmd_id: Optional[str] = None,
        mission_meta: Optional[Dict[str, Any]] = None,
        created_at: Optional[float] = None,
    ) -> Dict[str, Any]:
        now = float(created_at if created_at is not None else time.time())
        resolved_upload_id = upload_id or new_upload_id(now)
        resolved_cmd_id = cmd_id or new_cmd_id(now)
        expected_count = len(items)
        norm_mission_type = str(mission_type or "waypoints").lower()

        cmd_payload = {
            "upload_id": resolved_upload_id,
            "mission_type": norm_mission_type,
            "takeoff_alt": float(takeoff_alt),
            "first_wp_seq": int(first_wp_seq),
            "items": items,
            "waypoints": items,
            "expected_count": expected_count,
        }
        if mission_meta:
            cmd_payload["meta"] = mission_meta

        mission_payload_json = json.dumps(cmd_payload, separators=(",", ":"))

        with self._immediate_tx() as conn:
            conn.execute(
                """
                INSERT INTO commands (
                    cmd_id, cmd_type, priority, payload_json, status, created_at
                ) VALUES (?, 'UPLOAD_MISSION', 10, ?, 'PENDING', ?);
                """,
                (resolved_cmd_id, mission_payload_json, now),
            )
            conn.execute(
                """
                INSERT INTO mission_uploads (
                    upload_id, cmd_id, mission_type, expected_count, verified_count,
                    takeoff_alt, first_wp_seq, status, mission_payload_json,
                    error_message, created_at, updated_at
                ) VALUES (?, ?, ?, ?, 0, ?, ?, 'QUEUED', ?, NULL, ?, ?);
                """,
                (
                    resolved_upload_id,
                    resolved_cmd_id,
                    norm_mission_type,
                    expected_count,
                    float(takeoff_alt),
                    int(first_wp_seq),
                    mission_payload_json,
                    now,
                    now,
                ),
            )

        return {
            "upload_id": resolved_upload_id,
            "cmd_id": resolved_cmd_id,
            "mission_type": norm_mission_type,
            "expected_count": expected_count,
            "verified_count": 0,
            "takeoff_alt": float(takeoff_alt),
            "first_wp_seq": int(first_wp_seq),
            "status": "QUEUED",
            "created_at": now,
        }

    # ------------------------------------------------------------------
    # Atomic Claim & Expiry / Timeout Enforcement
    # ------------------------------------------------------------------

    def claim_pending_commands(self, now: Optional[float] = None) -> List[Dict[str, Any]]:
        """
        Atomically expires stale PENDING commands, times out stale CLAIMED commands,
        and claims all remaining PENDING commands ordered by priority ASC, created_at ASC.

        Never re-queues EXECUTE_MISSION, ARM, or TAKEOFF after expiry or timeout.
        """
        claim_now = float(now if now is not None else time.time())
        expired_err = "Command expired before Pi pickup"
        timeout_err = "Pi execution timeout"

        with self._immediate_tx() as conn:
            # 1. Mark stale PENDING commands as EXPIRED
            for cmd_type, ttl in PENDING_TTL_SECONDS.items():
                cutoff = claim_now - ttl
                expired_rows = conn.execute(
                    """
                    SELECT cmd_id FROM commands
                    WHERE status = 'PENDING' AND cmd_type = ? AND created_at < ?;
                    """,
                    (cmd_type, cutoff),
                ).fetchall()
                if not expired_rows:
                    continue
                expired_ids = [r["cmd_id"] for r in expired_rows]
                placeholders = ",".join("?" for _ in expired_ids)
                conn.execute(
                    f"""
                    UPDATE commands
                    SET status = 'EXPIRED',
                        completed_at = ?,
                        error_message = ?
                    WHERE cmd_id IN ({placeholders});
                    """,
                    [claim_now, expired_err, *expired_ids],
                )
                if cmd_type == "UPLOAD_MISSION":
                    conn.execute(
                        f"""
                        UPDATE mission_uploads
                        SET status = 'FAILED',
                            error_message = ?,
                            updated_at = ?
                        WHERE cmd_id IN ({placeholders})
                          AND status IN ('QUEUED', 'CLAIMED', 'UPLOADING');
                        """,
                        [expired_err, claim_now, *expired_ids],
                    )

            # 2. Mark timed-out CLAIMED commands as FAILED
            upload_cutoff = claim_now - UPLOAD_CLAIMED_TIMEOUT_SECONDS
            timed_out_uploads = conn.execute(
                """
                SELECT cmd_id FROM commands
                WHERE status = 'CLAIMED'
                  AND cmd_type = 'UPLOAD_MISSION'
                  AND claimed_at IS NOT NULL
                  AND claimed_at < ?;
                """,
                (upload_cutoff,),
            ).fetchall()
            if timed_out_uploads:
                upl_cmd_ids = [r["cmd_id"] for r in timed_out_uploads]
                placeholders = ",".join("?" for _ in upl_cmd_ids)
                conn.execute(
                    f"""
                    UPDATE commands
                    SET status = 'FAILED',
                        completed_at = ?,
                        error_message = ?
                    WHERE cmd_id IN ({placeholders});
                    """,
                    [claim_now, timeout_err, *upl_cmd_ids],
                )
                conn.execute(
                    f"""
                    UPDATE mission_uploads
                    SET status = 'FAILED',
                        error_message = ?,
                        updated_at = ?
                    WHERE cmd_id IN ({placeholders})
                      AND status IN ('QUEUED', 'CLAIMED', 'UPLOADING');
                    """,
                    [timeout_err, claim_now, *upl_cmd_ids],
                )

            other_cutoff = claim_now - DEFAULT_CLAIMED_TIMEOUT_SECONDS
            conn.execute(
                """
                UPDATE commands
                SET status = 'FAILED',
                    completed_at = ?,
                    error_message = ?
                WHERE status = 'CLAIMED'
                  AND cmd_type != 'UPLOAD_MISSION'
                  AND claimed_at IS NOT NULL
                  AND claimed_at < ?;
                """,
                (claim_now, timeout_err, other_cutoff),
            )

            # 3. Atomically select & claim remaining PENDING commands
            pending_rows = conn.execute(
                """
                SELECT cmd_id, cmd_type, priority, payload_json, created_at
                FROM commands
                WHERE status = 'PENDING'
                ORDER BY priority ASC, created_at ASC;
                """
            ).fetchall()

            if not pending_rows:
                return []

            claimed_ids = [r["cmd_id"] for r in pending_rows]
            placeholders = ",".join("?" for _ in claimed_ids)
            conn.execute(
                f"""
                UPDATE commands
                SET status = 'CLAIMED',
                    claimed_at = ?
                WHERE cmd_id IN ({placeholders});
                """,
                [claim_now, *claimed_ids],
            )
            conn.execute(
                f"""
                UPDATE mission_uploads
                SET status = 'CLAIMED',
                    updated_at = ?
                WHERE cmd_id IN ({placeholders})
                  AND status = 'QUEUED';
                """,
                [claim_now, *claimed_ids],
            )

        claimed_commands: List[Dict[str, Any]] = []
        for row in pending_rows:
            try:
                payload_dict = json.loads(row["payload_json"])
            except Exception:
                payload_dict = {}
            cmd_id = row["cmd_id"]
            cmd_type = row["cmd_type"]
            created_at = float(row["created_at"])
            claimed_commands.append(
                {
                    # New strict Cloud Relay contract fields
                    "cmd_id": cmd_id,
                    "cmd_type": cmd_type,
                    "priority": int(row["priority"]),
                    "payload": payload_dict,
                    "status": "CLAIMED",
                    "created_at": created_at,
                    "claimed_at": claim_now,
                    # Backward-compatible aliases for pre-Step-2 companion client
                    "id": cmd_id,
                    "command": cmd_type,
                    "params": payload_dict,
                    "timestamp": created_at,
                }
            )
        return claimed_commands

    # ------------------------------------------------------------------
    # Status Updates & Lookups
    # ------------------------------------------------------------------

    def update_mission_upload_status(
        self,
        upload_id: Optional[str],
        status: str,
        verified_count: int = 0,
        cmd_id: Optional[str] = None,
        error_message: Optional[str] = None,
        now: Optional[float] = None,
    ) -> Optional[Dict[str, Any]]:
        update_now = float(now if now is not None else time.time())
        req_status = str(status).upper()
        req_verified_count = int(verified_count or 0)

        with self._immediate_tx() as conn:
            row = None
            if upload_id:
                row = conn.execute(
                    "SELECT * FROM mission_uploads WHERE upload_id = ?;",
                    (upload_id,),
                ).fetchone()
            if row is None and cmd_id:
                row = conn.execute(
                    "SELECT * FROM mission_uploads WHERE cmd_id = ?;",
                    (cmd_id,),
                ).fetchone()
            if row is None:
                return None

            resolved_upload_id = row["upload_id"]
            resolved_cmd_id = cmd_id or row["cmd_id"]
            expected_count = int(row["expected_count"])

            final_status = req_status
            final_error = error_message

            if req_status == "VERIFIED":
                if req_verified_count == expected_count and expected_count >= 3:
                    final_status = "VERIFIED"
                    final_error = None
                else:
                    final_status = "FAILED"
                    final_error = (
                        f"EEPROM count mismatch: expected {expected_count}, "
                        f"verified {req_verified_count}"
                    )
            elif req_status == "FAILED":
                final_status = "FAILED"
                final_error = error_message or "Mission upload failed"
            elif req_status in ("UPLOADING", "CLAIMED"):
                if row["status"] in ("VERIFIED", "FAILED"):
                    final_status = row["status"]
                    final_error = row["error_message"]
                    req_verified_count = int(row["verified_count"])
            else:
                final_status = "FAILED"
                final_error = error_message or f"Invalid upload status '{req_status}'"

            conn.execute(
                """
                UPDATE mission_uploads
                SET status = ?,
                    verified_count = ?,
                    error_message = ?,
                    updated_at = ?
                WHERE upload_id = ?;
                """,
                (final_status, req_verified_count, final_error, update_now, resolved_upload_id),
            )

            if final_status == "VERIFIED":
                result_json = json.dumps(
                    {
                        "upload_id": resolved_upload_id,
                        "expected_count": expected_count,
                        "verified_count": req_verified_count,
                        "verified": True,
                    },
                    separators=(",", ":"),
                )
                conn.execute(
                    """
                    UPDATE commands
                    SET status = 'COMPLETED',
                        completed_at = ?,
                        result_json = ?,
                        error_message = NULL
                    WHERE cmd_id = ?;
                    """,
                    (update_now, result_json, resolved_cmd_id),
                )
            elif final_status == "FAILED":
                conn.execute(
                    """
                    UPDATE commands
                    SET status = 'FAILED',
                        completed_at = ?,
                        error_message = ?
                    WHERE cmd_id = ?;
                    """,
                    (update_now, final_error, resolved_cmd_id),
                )

            updated = conn.execute(
                "SELECT * FROM mission_uploads WHERE upload_id = ?;",
                (resolved_upload_id,),
            ).fetchone()

        return self._format_upload_row(updated)

    def update_command_result(
        self,
        cmd_id: str,
        status: str,
        result: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None,
        now: Optional[float] = None,
    ) -> Optional[Dict[str, Any]]:
        update_now = float(now if now is not None else time.time())
        norm_status = str(status).upper()
        if norm_status not in ("COMPLETED", "FAILED", "EXPIRED", "CLAIMED", "PENDING"):
            norm_status = "FAILED"
        result_json = json.dumps(result, separators=(",", ":")) if result is not None else None

        with self._immediate_tx() as conn:
            existing = conn.execute(
                "SELECT * FROM commands WHERE cmd_id = ?;",
                (cmd_id,),
            ).fetchone()
            if existing is None:
                return None

            completed_at = update_now if norm_status in ("COMPLETED", "FAILED", "EXPIRED") else None
            conn.execute(
                """
                UPDATE commands
                SET status = ?,
                    completed_at = COALESCE(?, completed_at),
                    result_json = COALESCE(?, result_json),
                    error_message = ?
                WHERE cmd_id = ?;
                """,
                (norm_status, completed_at, result_json, error_message, cmd_id),
            )
            if norm_status == "FAILED" and existing["cmd_type"] == "UPLOAD_MISSION":
                conn.execute(
                    """
                    UPDATE mission_uploads
                    SET status = 'FAILED',
                        error_message = COALESCE(?, error_message, 'Mission upload failed'),
                        updated_at = ?
                    WHERE cmd_id = ? AND status IN ('QUEUED', 'CLAIMED', 'UPLOADING');
                    """,
                    (error_message, update_now, cmd_id),
                )

            updated = conn.execute(
                "SELECT * FROM commands WHERE cmd_id = ?;",
                (cmd_id,),
            ).fetchone()
        return self._format_command_row(updated)

    def get_mission_upload_status(self, upload_id: str) -> Optional[Dict[str, Any]]:
        with self._read_conn() as conn:
            row = conn.execute(
                "SELECT * FROM mission_uploads WHERE upload_id = ?;",
                (upload_id,),
            ).fetchone()
        return self._format_upload_row(row) if row else None

    def get_latest_mission_upload(self) -> Optional[Dict[str, Any]]:
        with self._read_conn() as conn:
            row = conn.execute(
                """
                SELECT * FROM mission_uploads
                ORDER BY created_at DESC, rowid DESC
                LIMIT 1;
                """
            ).fetchone()
        return self._format_upload_row(row) if row else None

    def get_command_status(self, cmd_id: str) -> Optional[Dict[str, Any]]:
        with self._read_conn() as conn:
            row = conn.execute(
                "SELECT * FROM commands WHERE cmd_id = ?;",
                (cmd_id,),
            ).fetchone()
        return self._format_command_row(row) if row else None

    def invalidate_verified_uploads_and_queue_clear(
        self, now: Optional[float] = None
    ) -> Dict[str, Any]:
        clear_now = float(now if now is not None else time.time())
        clear_cmd_id = new_cmd_id(clear_now)
        payload_json = json.dumps({"reason": "Operator mission clear"}, separators=(",", ":"))
        with self._immediate_tx() as conn:
            conn.execute(
                """
                UPDATE mission_uploads
                SET status = 'FAILED',
                    error_message = 'Cleared by operator',
                    updated_at = ?
                WHERE status IN ('QUEUED', 'CLAIMED', 'UPLOADING', 'VERIFIED');
                """,
                (clear_now,),
            )
            conn.execute(
                """
                INSERT INTO commands (
                    cmd_id, cmd_type, priority, payload_json, status, created_at
                ) VALUES (?, 'CLEAR_MISSION', 10, ?, 'PENDING', ?);
                """,
                (clear_cmd_id, payload_json, clear_now),
            )
        return {
            "cmd_id": clear_cmd_id,
            "cmd_type": "CLEAR_MISSION",
            "priority": 10,
            "status": "PENDING",
            "created_at": clear_now,
        }

    # ------------------------------------------------------------------
    # Row Formatters
    # ------------------------------------------------------------------

    @staticmethod
    def _format_upload_row(row: sqlite3.Row) -> Dict[str, Any]:
        expected_count = int(row["expected_count"])
        verified_count = int(row["verified_count"])
        status = str(row["status"])
        verified = bool(
            status == "VERIFIED"
            and verified_count == expected_count
            and expected_count >= 3
        )
        return {
            "upload_id": row["upload_id"],
            "cmd_id": row["cmd_id"],
            "mission_type": row["mission_type"],
            "status": status,
            "expected_count": expected_count,
            "verified_count": verified_count,
            "verified": verified,
            "takeoff_alt": float(row["takeoff_alt"]),
            "first_wp_seq": int(row["first_wp_seq"]),
            "error_message": row["error_message"],
            "created_at": float(row["created_at"]),
            "updated_at": float(row["updated_at"]),
        }

    @staticmethod
    def _format_command_row(row: sqlite3.Row) -> Dict[str, Any]:
        try:
            payload = json.loads(row["payload_json"])
        except Exception:
            payload = {}
        try:
            result = json.loads(row["result_json"]) if row["result_json"] else None
        except Exception:
            result = None
        return {
            "cmd_id": row["cmd_id"],
            "cmd_type": row["cmd_type"],
            "priority": int(row["priority"]),
            "payload": payload,
            "status": row["status"],
            "created_at": float(row["created_at"]),
            "claimed_at": float(row["claimed_at"]) if row["claimed_at"] is not None else None,
            "completed_at": float(row["completed_at"]) if row["completed_at"] is not None else None,
            "result": result,
            "error_message": row["error_message"],
        }


cloud_db = CloudDatabase()

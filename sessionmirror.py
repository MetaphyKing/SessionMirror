#!/usr/bin/env python3
"""
SessionMirror - Session Context Capture and Restore for AI Agents

Captures structured session context at session end and restores it as injectable
prompt text at session start. Enables seamless continuation across restarts,
platform switches, or agent handoffs. Think "git stash" for AI agent context.

Author: ATLAS (Team Brain)
For: Logan Smith / Metaphy LLC
Version: 1.0
Date: 2026-03-02
License: MIT
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


__version__ = "1.0.0"
DEFAULT_STORAGE = os.environ.get(
    "SESSIONMIRROR_STORAGE_PATH",
    r"D:\BEACON_HQ\MEMORY_CORE_V2\02_SESSION_LOGS\SESSION_MIRRORS",
)
CHARS_PER_TOKEN_EST = 4


class ContextCapture:
    """
    Collects context from various sources into a unified snapshot dict.
    """

    def from_conversation(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        """Extract context from conversation history."""
        if not messages:
            return {
                "conversation_summary": "",
                "key_decisions": [],
                "working_memory": {"people": {}, "projects": {}, "facts": []},
            }
        summary_parts = []
        decisions = []
        for msg in messages[-20:]:
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
            if isinstance(content, list):
                content = " ".join(
                    str(p.get("text", p)) for p in content if isinstance(p, dict)
                )
            if role == "user" and content:
                summary_parts.append(f"User: {content[:200]}...")
            elif role in ("assistant", "system") and content:
                if "decision" in content.lower() or "decided" in content.lower():
                    decisions.append({"decision": content[:300], "rationale": ""})
                summary_parts.append(f"{role}: {content[:200]}...")
        return {
            "conversation_summary": " ".join(summary_parts)[:2000] if summary_parts else "",
            "key_decisions": decisions[:10],
            "working_memory": {"people": {}, "projects": {}, "facts": []},
        }

    def from_files(
        self, file_paths: list[dict[str, Any]] | list[str]
    ) -> list[dict[str, Any]]:
        """Extract file manifest from file_paths."""
        result = []
        for item in file_paths or []:
            if isinstance(item, dict):
                result.append({
                    "path": item.get("path", ""),
                    "action": item.get("action", "modified"),
                    "summary": item.get("summary", ""),
                })
            elif isinstance(item, str):
                result.append({"path": item, "action": "modified", "summary": ""})
        return result

    def from_tasks(
        self,
        task_list: dict[str, list[str]] | list[str] | None,
    ) -> dict[str, list[str]]:
        """Map task list to tasks schema."""
        if not task_list:
            return {
                "completed": [],
                "in_progress": [],
                "pending": [],
                "blocked": [],
            }
        if isinstance(task_list, dict):
            return {
                "completed": task_list.get("completed", []),
                "in_progress": task_list.get("in_progress", []),
                "pending": task_list.get("pending", []),
                "blocked": task_list.get("blocked", []),
            }
        if isinstance(task_list, list):
            return {
                "completed": [],
                "in_progress": task_list[:5],
                "pending": [],
                "blocked": [],
            }
        return {"completed": [], "in_progress": [], "pending": [], "blocked": []}

    def from_environment(self) -> dict[str, Any]:
        """Capture environment state. Uses DevSnapshot if available, else stub."""
        try:
            sys.path.insert(0, str(Path(__file__).parent.parent))
            from devsnapshot import DevSnapshot
            ds = DevSnapshot()
            return ds.capture() if hasattr(ds, "capture") else {}
        except ImportError:
            pass
        return {"branch": "unknown", "running_services": []}


class ContextInjector:
    """Generates injectable prompt text from a snapshot."""

    def generate_prompt(
        self,
        snapshot: dict[str, Any],
        format_type: str = "markdown",
        max_tokens: Optional[int] = None,
    ) -> str:
        """Generate injectable prompt from snapshot."""
        parts = []
        parts.append("# Previous Session Context")
        parts.append(f"\nCaptured: {snapshot.get('captured_at', '')}")
        parts.append(f"Agent: {snapshot.get('agent_name', '')}")
        parts.append(f"Platform: {snapshot.get('platform', 'unknown')}")
        if snapshot.get("session_chain"):
            parts.append(f"Session chain: {', '.join(snapshot['session_chain'])}")
        parts.append("")

        tasks = snapshot.get("tasks", {})
        if any(tasks.get(k) for k in ("completed", "in_progress", "pending", "blocked")):
            parts.append("## Tasks")
            for key, label in [
                ("completed", "Completed"),
                ("in_progress", "In Progress"),
                ("pending", "Pending"),
                ("blocked", "Blocked"),
            ]:
                items = tasks.get(key, [])
                if items:
                    parts.append(f"\n### {label}")
                    for item in items:
                        parts.append(f"- {item}")
            parts.append("")

        if snapshot.get("conversation_summary"):
            parts.append("## Conversation Summary")
            parts.append(snapshot["conversation_summary"])
            parts.append("")

        if snapshot.get("key_decisions"):
            parts.append("## Key Decisions")
            for d in snapshot["key_decisions"]:
                parts.append(f"- {d.get('decision', '')}")
                if d.get("rationale"):
                    parts.append(f"  Rationale: {d['rationale']}")
            parts.append("")

        if snapshot.get("files_touched"):
            parts.append("## Files Touched")
            for f in snapshot["files_touched"]:
                parts.append(f"- {f.get('path', '')} ({f.get('action', 'modified')})")
            parts.append("")

        if snapshot.get("unfinished_business"):
            parts.append("## Unfinished Business")
            for item in snapshot["unfinished_business"]:
                parts.append(f"- {item}")
            parts.append("")

        if snapshot.get("next_session_priority"):
            parts.append("## Next Session Priority")
            parts.append(snapshot["next_session_priority"])

        text = "\n".join(parts)
        if max_tokens:
            text = self._truncate_to_tokens(text, max_tokens)
        return text

    def _truncate_to_tokens(self, text: str, max_tokens: int) -> str:
        """Truncate text to approximate token count. Uses ContextCompressor if available."""
        max_chars = max_tokens * CHARS_PER_TOKEN_EST
        if len(text) <= max_chars:
            return text
        try:
            sys.path.insert(0, str(Path(__file__).parent.parent))
            from contextcompressor import ContextCompressor
            cc = ContextCompressor()
            compressed, _ = cc.compress_text(text, query="session context")
            if len(compressed) <= max_chars:
                return compressed
            return compressed[: max_chars - 20] + "\n\n[... truncated]"
        except (ImportError, AttributeError, TypeError, ValueError):
            pass
        return text[: max_chars - 20] + "\n\n[... truncated]"

    def generate_compressed(
        self, snapshot: dict[str, Any], target_tokens: int
    ) -> str:
        """Generate token-compressed version."""
        return self.generate_prompt(snapshot, max_tokens=target_tokens)

    def generate_for_agent(
        self, snapshot: dict[str, Any], agent_name: str
    ) -> str:
        """Generate agent-specific restoration with role adaptation."""
        base = self.generate_prompt(snapshot)
        return f"## Context handoff from {snapshot.get('agent_name', 'unknown')} to {agent_name}\n\n{base}"


class SessionMirror:
    """
    Main interface for SessionMirror - capture and restore session context.
    """

    def __init__(self, storage_path: Optional[str | Path] = None):
        self.storage_root = Path(storage_path or DEFAULT_STORAGE)
        self.capture_ctx = ContextCapture()
        self.injector = ContextInjector()
        self._ensure_storage()

    def _ensure_storage(self) -> None:
        """Create storage directory if missing."""
        try:
            self.storage_root.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            sys.stderr.write(f"[!] SessionMirror: Cannot create storage: {e}\n")

    def _gen_snapshot_id(self, agent_name: str) -> str:
        """Generate snapshot ID: mirror_YYYYMMDD_HHMMSS_xxx."""
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        h = hashlib.sha256(f"{agent_name}{ts}".encode()).hexdigest()[:6]
        return f"mirror_{ts}_{h}"

    def _get_index_path(self) -> Path:
        return self.storage_root / "index.json"

    def _load_index(self) -> dict[str, Any]:
        try:
            with open(self._get_index_path(), encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _save_index(self, index: dict[str, Any]) -> None:
        try:
            with open(self._get_index_path(), "w", encoding="utf-8") as f:
                json.dump(index, f, indent=2)
        except OSError as e:
            sys.stderr.write(f"[!] SessionMirror: Cannot save index: {e}\n")

    def capture(
        self,
        session_data: dict[str, Any],
        agent_name: str,
        platform: str = "unknown",
    ) -> str:
        """
        Capture full session context. Returns snapshot_id.
        """
        snapshot_id = self._gen_snapshot_id(agent_name)
        conv = session_data.get("conversation", session_data.get("messages", []))
        conv_ctx = self.capture_ctx.from_conversation(conv)
        tasks = self.capture_ctx.from_tasks(
            session_data.get("tasks", session_data.get("task_list"))
        )
        files = self.capture_ctx.from_files(
            session_data.get("files_touched", session_data.get("file_paths", []))
        )
        env = session_data.get("environment")
        if env is None:
            env = self.capture_ctx.from_environment()

        snapshot = {
            "snapshot_id": snapshot_id,
            "version": "1.0",
            "captured_at": datetime.now().isoformat(),
            "agent_name": agent_name,
            "platform": platform,
            "session_chain": session_data.get("session_chain", []),
            "tasks": tasks,
            "conversation_summary": conv_ctx.get("conversation_summary", ""),
            "key_decisions": conv_ctx.get("key_decisions", []),
            "working_memory": session_data.get("working_memory", conv_ctx.get("working_memory", {})),
            "files_touched": files,
            "environment": env,
            "unfinished_business": session_data.get("unfinished_business", []),
            "sentiment": session_data.get("sentiment", ""),
            "urgency": session_data.get("urgency", ""),
            "next_session_priority": session_data.get("next_session_priority", ""),
        }

        agent_dir = self.storage_root / agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        snap_path = agent_dir / f"{snapshot_id}.json"
        with open(snap_path, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, indent=2)

        index = self._load_index()
        if agent_name not in index:
            index[agent_name] = {"latest": snapshot_id, "count": 0}
        index[agent_name]["latest"] = snapshot_id
        index[agent_name]["count"] = index[agent_name].get("count", 0) + 1
        self._save_index(index)
        return snapshot_id

    def restore(
        self,
        snapshot_id: str,
        target_agent: Optional[str] = None,
        detail_level: str = "full",
        max_tokens: Optional[int] = None,
    ) -> str:
        """Restore context as injectable prompt text."""
        snap = self._load_snapshot(snapshot_id)
        if not snap:
            return "# No context available\n\nSnapshot not found or corrupt."
        if target_agent:
            return self.injector.generate_for_agent(snap, target_agent)
        if max_tokens:
            return self.injector.generate_compressed(snap, max_tokens)
        return self.injector.generate_prompt(snap, max_tokens=max_tokens)

    def _load_snapshot(self, snapshot_id: str) -> Optional[dict[str, Any]]:
        """Load snapshot by ID. Search all agent dirs."""
        for agent_dir in self.storage_root.iterdir():
            if not agent_dir.is_dir():
                continue
            snap_path = agent_dir / f"{snapshot_id}.json"
            if snap_path.exists():
                try:
                    with open(snap_path, encoding="utf-8") as f:
                        return json.load(f)
                except (json.JSONDecodeError, OSError):
                    return None
        return None

    def chain(self, previous_id: str, current_id: str) -> None:
        """Link two sessions in a chain."""
        index = self._load_index()
        if "chains" not in index:
            index["chains"] = {}
        if current_id not in index["chains"]:
            index["chains"][current_id] = []
        if previous_id not in index["chains"][current_id]:
            index["chains"][current_id].append(previous_id)
        self._save_index(index)
        snap_path = self._find_snapshot_path(current_id)
        if snap_path:
            try:
                with open(snap_path, encoding="utf-8") as f:
                    snap = json.load(f)
                snap["session_chain"] = index["chains"].get(current_id, [])
                with open(snap_path, "w", encoding="utf-8") as f:
                    json.dump(snap, f, indent=2)
            except (json.JSONDecodeError, OSError):
                pass

    def _find_snapshot_path(self, snapshot_id: str) -> Optional[Path]:
        for agent_dir in self.storage_root.iterdir():
            if agent_dir.is_dir():
                p = agent_dir / f"{snapshot_id}.json"
                if p.exists():
                    return p
        return None

    def diff(self, snapshot_id_1: str, snapshot_id_2: str) -> dict[str, Any]:
        """Compare two snapshots."""
        s1 = self._load_snapshot(snapshot_id_1)
        s2 = self._load_snapshot(snapshot_id_2)
        if not s1 or not s2:
            return {"error": "One or both snapshots not found"}
        result = {"added_tasks": [], "removed_tasks": [], "changed_files": []}
        for key in ("completed", "in_progress", "pending"):
            a = set(s1.get("tasks", {}).get(key, []))
            b = set(s2.get("tasks", {}).get(key, []))
            result["added_tasks"].extend(list(b - a))
            result["removed_tasks"].extend(list(a - b))
        f1 = {f["path"] for f in s1.get("files_touched", [])}
        f2 = {f["path"] for f in s2.get("files_touched", [])}
        result["changed_files"] = list(f2 - f1)
        return result

    def list_snapshots(
        self,
        agent: Optional[str] = None,
        project: Optional[str] = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        """List available snapshots with optional filters."""
        results = []
        dirs = [self.storage_root / agent] if agent else list(self.storage_root.iterdir())
        for d in dirs:
            if isinstance(d, str):
                d = Path(d)
            if not d.is_dir() or d.name == "index.json":
                continue
            for f in sorted(d.glob("mirror_*.json"), reverse=True)[:limit]:
                try:
                    with open(f, encoding="utf-8") as fp:
                        snap = json.load(fp)
                    if project and snap.get("platform") != project:
                        continue
                    results.append({
                        "snapshot_id": snap.get("snapshot_id"),
                        "agent_name": snap.get("agent_name"),
                        "captured_at": snap.get("captured_at"),
                    })
                except (json.JSONDecodeError, OSError):
                    continue
        return sorted(results, key=lambda x: x.get("captured_at", ""), reverse=True)[:limit]


def main() -> int:
    """CLI entry point."""
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except AttributeError:
            pass

    import argparse
    parser = argparse.ArgumentParser(
        description="SessionMirror - Session context capture and restore",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", help="Command")
    cap = sub.add_parser("capture", help="Capture session")
    cap.add_argument("--agent", "-a", required=True, help="Agent name")
    cap.add_argument("--description", "-d", default="", help="Session description")
    cap.add_argument("--platform", "-p", default="unknown", help="Platform")
    rest = sub.add_parser("restore", help="Restore session")
    rest.add_argument("snapshot_id", help="Snapshot ID (e.g. mirror_20260207_233015)")
    rest.add_argument("--format", "-f", default="markdown", help="Output format")
    rest.add_argument("--max-tokens", "-m", type=int, help="Max tokens")
    rest.add_argument("--for-agent", help="Target agent for handoff")
    lis = sub.add_parser("list", help="List snapshots")
    lis.add_argument("--agent", "-a", help="Filter by agent")
    lis.add_argument("--limit", "-l", type=int, default=10, help="Limit")
    diff_cmd = sub.add_parser("diff", help="Compare two snapshots")
    diff_cmd.add_argument("id1", help="First snapshot ID")
    diff_cmd.add_argument("id2", help="Second snapshot ID")
    chain_cmd = sub.add_parser("chain", help="Chain two sessions")
    chain_cmd.add_argument("previous_id", help="Previous snapshot ID")
    chain_cmd.add_argument("current_id", help="Current snapshot ID")
    parser.add_argument("--version", action="version", version=f"SessionMirror {__version__}")
    args = parser.parse_args()

    mirror = SessionMirror()

    if args.command == "capture":
        session_data = {"next_session_priority": args.description or "Continue work"}
        sid = mirror.capture(session_data, args.agent, args.platform)
        print(f"[OK] Captured: {sid}")
        return 0
    if args.command == "restore":
        out = mirror.restore(
            args.snapshot_id,
            target_agent=getattr(args, "for_agent", None),
            max_tokens=getattr(args, "max_tokens", None),
        )
        print(out)
        return 0
    if args.command == "list":
        snaps = mirror.list_snapshots(
            agent=getattr(args, "agent", None),
            limit=getattr(args, "limit", 10),
        )
        for s in snaps:
            print(f"{s['snapshot_id']} | {s['agent_name']} | {s['captured_at']}")
        return 0
    if args.command == "diff":
        d = mirror.diff(args.id1, args.id2)
        print(json.dumps(d, indent=2))
        return 0
    if args.command == "chain":
        mirror.chain(args.previous_id, args.current_id)
        print("[OK] Sessions chained")
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())

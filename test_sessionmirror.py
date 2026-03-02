#!/usr/bin/env python3
"""
Comprehensive test suite for SessionMirror.

Tests cover: core capture/restore, edge cases, error handling, CLI.
Run: python test_sessionmirror.py
"""

import json
import os
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent))

from sessionmirror import (
    ContextCapture,
    ContextInjector,
    SessionMirror,
    __version__,
)


class TestContextCapture(unittest.TestCase):
    """Test ContextCapture component."""

    def setUp(self):
        self.capture = ContextCapture()

    def test_from_conversation_empty(self):
        result = self.capture.from_conversation([])
        self.assertEqual(result["conversation_summary"], "")
        self.assertEqual(result["key_decisions"], [])
        self.assertIn("working_memory", result)

    def test_from_conversation_with_messages(self):
        messages = [
            {"role": "user", "content": "Fix the bug"},
            {"role": "assistant", "content": "I decided to use approach X"},
        ]
        result = self.capture.from_conversation(messages)
        self.assertIn("Fix the bug", result["conversation_summary"])
        self.assertGreaterEqual(len(result["key_decisions"]), 0)

    def test_from_files_empty(self):
        self.assertEqual(self.capture.from_files([]), [])

    def test_from_files_dict_list(self):
        files = [{"path": "a.py", "action": "modified", "summary": "Fixed bug"}]
        result = self.capture.from_files(files)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["path"], "a.py")

    def test_from_files_string_list(self):
        result = self.capture.from_files(["x.py", "y.py"])
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["path"], "x.py")

    def test_from_tasks_dict(self):
        tasks = {"completed": ["a"], "in_progress": ["b"], "pending": ["c"], "blocked": []}
        result = self.capture.from_tasks(tasks)
        self.assertEqual(result["completed"], ["a"])
        self.assertEqual(result["in_progress"], ["b"])

    def test_from_tasks_list(self):
        result = self.capture.from_tasks(["task1", "task2"])
        self.assertIn("task1", result["in_progress"])

    def test_from_tasks_none(self):
        result = self.capture.from_tasks(None)
        self.assertEqual(result["completed"], [])

    def test_from_environment_returns_dict(self):
        result = self.capture.from_environment()
        self.assertIsInstance(result, dict)
        self.assertIn("branch", result)


class TestContextInjector(unittest.TestCase):
    """Test ContextInjector component."""

    def setUp(self):
        self.injector = ContextInjector()

    def test_generate_prompt_minimal(self):
        snap = {
            "captured_at": "2026-02-07T12:00:00",
            "agent_name": "FORGE",
            "platform": "cursor",
            "tasks": {},
            "conversation_summary": "",
            "key_decisions": [],
        }
        out = self.injector.generate_prompt(snap)
        self.assertIn("Previous Session Context", out)
        self.assertIn("FORGE", out)

    def test_generate_prompt_with_tasks(self):
        snap = {
            "captured_at": "2026-02-07T12:00:00",
            "agent_name": "ATLAS",
            "platform": "cursor",
            "tasks": {"completed": ["Built X"], "in_progress": ["Testing Y"]},
            "conversation_summary": "",
            "key_decisions": [],
        }
        out = self.injector.generate_prompt(snap)
        self.assertIn("Built X", out)
        self.assertIn("Testing Y", out)

    def test_generate_prompt_truncates_on_max_tokens(self):
        snap = {
            "captured_at": "2026-02-07T12:00:00",
            "agent_name": "FORGE",
            "platform": "cursor",
            "tasks": {},
            "conversation_summary": "x" * 5000,
            "key_decisions": [],
        }
        out = self.injector.generate_prompt(snap, max_tokens=100)
        self.assertLessEqual(len(out), 500)

    def test_generate_for_agent(self):
        snap = {"agent_name": "FORGE", "captured_at": "2026-02-07", "tasks": {}}
        out = self.injector.generate_for_agent(snap, "BOLT")
        self.assertIn("FORGE", out)
        self.assertIn("BOLT", out)


class TestSessionMirrorCore(unittest.TestCase):
    """Test SessionMirror core functionality."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.mirror = SessionMirror(storage_path=self.tmp)

    def tearDown(self):
        import shutil
        if os.path.exists(self.tmp):
            shutil.rmtree(self.tmp, ignore_errors=True)

    def test_capture_returns_snapshot_id(self):
        session_data = {"next_session_priority": "Continue"}
        sid = self.mirror.capture(session_data, "FORGE")
        self.assertTrue(sid.startswith("mirror_"))
        self.assertIn("2026", sid)

    def test_capture_persists_json(self):
        session_data = {"tasks": {"completed": ["A"]}, "next_session_priority": "X"}
        sid = self.mirror.capture(session_data, "ATLAS")
        agent_dir = Path(self.tmp) / "ATLAS"
        snap_file = agent_dir / f"{sid}.json"
        self.assertTrue(snap_file.exists())
        with open(snap_file, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["agent_name"], "ATLAS")
        self.assertEqual(data["tasks"]["completed"], ["A"])

    def test_restore_returns_prompt(self):
        session_data = {"next_session_priority": "Test"}
        sid = self.mirror.capture(session_data, "FORGE")
        out = self.mirror.restore(sid)
        self.assertIn("Previous Session Context", out)
        self.assertIn("FORGE", out)

    def test_restore_missing_returns_graceful_message(self):
        out = self.mirror.restore("mirror_19990101_000000_xxxxxx")
        self.assertIn("No context available", out)

    def test_list_snapshots(self):
        self.mirror.capture({}, "FORGE")
        self.mirror.capture({}, "ATLAS")
        snaps = self.mirror.list_snapshots()
        self.assertGreaterEqual(len(snaps), 2)

    def test_list_snapshots_filter_by_agent(self):
        self.mirror.capture({}, "FORGE")
        self.mirror.capture({}, "ATLAS")
        snaps = self.mirror.list_snapshots(agent="FORGE")
        self.assertEqual(all(s["agent_name"] == "FORGE" for s in snaps), True)

    def test_chain_links_snapshots(self):
        s1 = self.mirror.capture({}, "FORGE")
        s2 = self.mirror.capture({"session_chain": [s1]}, "FORGE")
        self.mirror.chain(s1, s2)
        index_path = Path(self.tmp) / "index.json"
        self.assertTrue(index_path.exists())
        with open(index_path, encoding="utf-8") as f:
            idx = json.load(f)
        self.assertIn("chains", idx)
        self.assertIn(s2, idx["chains"])

    def test_diff_two_snapshots(self):
        self.mirror.capture({"tasks": {"completed": ["A"]}}, "FORGE")
        s1 = self.mirror.capture({"tasks": {"in_progress": ["B"]}}, "FORGE")
        s2 = self.mirror.capture({"tasks": {"completed": ["A", "B"]}}, "FORGE")
        d = self.mirror.diff(s1, s2)
        self.assertIn("added_tasks", d)
        self.assertIn("removed_tasks", d)


class TestSessionMirrorEdgeCases(unittest.TestCase):
    """Test edge cases and error handling."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.mirror = SessionMirror(storage_path=self.tmp)

    def tearDown(self):
        import shutil
        if os.path.exists(self.tmp):
            shutil.rmtree(self.tmp, ignore_errors=True)

    def test_capture_empty_session_data(self):
        sid = self.mirror.capture({}, "FORGE")
        self.assertTrue(sid.startswith("mirror_"))

    def test_capture_with_conversation(self):
        session = {
            "conversation": [{"role": "user", "content": "Hello"}],
            "next_session_priority": "X",
        }
        sid = self.mirror.capture(session, "FORGE")
        out = self.mirror.restore(sid)
        self.assertIn("Hello", out)

    def test_restore_with_max_tokens(self):
        session = {"conversation_summary": "Long " * 500, "next_session_priority": "X"}
        sid = self.mirror.capture(session, "FORGE")
        out = self.mirror.restore(sid, max_tokens=50)
        self.assertLess(len(out), 300)


class TestSessionMirrorCLI(unittest.TestCase):
    """Test CLI interface."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.environ["SESSIONMIRROR_STORAGE_PATH"] = self.tmp

    def tearDown(self):
        import shutil
        if os.path.exists(self.tmp):
            shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("SESSIONMIRROR_STORAGE_PATH", None)

    def test_version_flag(self):
        from sessionmirror import main
        import io
        old = sys.argv
        sys.argv = ["sessionmirror", "--version"]
        try:
            with self.assertRaises(SystemExit) as cm:
                main()
            self.assertEqual(cm.exception.code, 0)
        finally:
            sys.argv = old


def run_tests():
    """Run all tests with summary."""
    print("=" * 70)
    print("TESTING: SessionMirror v" + __version__)
    print("=" * 70)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestContextCapture))
    suite.addTests(loader.loadTestsFromTestCase(TestContextInjector))
    suite.addTests(loader.loadTestsFromTestCase(TestSessionMirrorCore))
    suite.addTests(loader.loadTestsFromTestCase(TestSessionMirrorEdgeCases))
    suite.addTests(loader.loadTestsFromTestCase(TestSessionMirrorCLI))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    print("\n" + "=" * 70)
    passed = result.testsRun - len(result.failures) - len(result.errors)
    print(f"RESULTS: {result.testsRun} tests | Passed: {passed}")
    if result.failures:
        print(f"[X] Failed: {len(result.failures)}")
    if result.errors:
        print(f"[X] Errors: {len(result.errors)}")
    print("=" * 70)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())

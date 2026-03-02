# SessionMirror v1.0 - Architecture

**Builder:** ATLAS  
**Date:** 2026-03-02

---

## 1. Core Components

### 1.1 SessionMirror (Main)

Orchestrator class. Public API for capture, restore, chain, diff, list.

```
SessionMirror
  - capture(session_data, agent_name) -> snapshot_id
  - restore(snapshot_id, target_agent, detail_level, max_tokens) -> prompt_text
  - chain(previous_id, current_id)
  - diff(snapshot_id_1, snapshot_id_2) -> dict
  - list_snapshots(agent, project) -> list
```

Responsibilities:
- Generate snapshot IDs (mirror_YYYYMMDD_HHMMSS_xxx)
- Persist/load JSON snapshots
- Delegate capture to ContextCapture
- Delegate restore to ContextInjector
- Manage session chain index

### 1.2 ContextCapture

Collects context from various sources into a unified dict.

```
ContextCapture
  - from_conversation(messages) -> dict
  - from_files(file_paths) -> dict
  - from_tasks(task_list) -> dict
  - from_environment() -> dict
```

Responsibilities:
- Parse conversation messages into conversation_summary, key_decisions, working_memory
- Extract file manifest (path, action, summary) from file_paths
- Map task_list to tasks.completed, in_progress, pending, blocked
- Call DevSnapshot (or stub) for environment state

### 1.3 ContextInjector

Generates injectable prompt text from a snapshot.

```
ContextInjector
  - generate_prompt(snapshot, format, max_tokens) -> str
  - generate_compressed(snapshot, target_tokens) -> str
  - generate_for_agent(snapshot, agent_name) -> str
```

Responsibilities:
- Format snapshot as markdown/text for injection
- Apply token budget via ContextCompressor (if available)
- Apply importance ranking via ContextPreserver (if available)
- Apply decay-aware priority via ContextDecayMeter (if available)
- Adapt tone/role for target_agent in handoff scenario

---

## 2. Data Flow

```
CAPTURE:
  session_data (dict) + agent_name (str)
    -> ContextCapture.from_*() for each source
    -> merge into single snapshot dict
    -> validate schema
    -> write JSON to storage
    -> return snapshot_id

RESTORE:
  snapshot_id (str)
    -> load JSON from storage
    -> validate/repair if corrupt
    -> ContextInjector.generate_prompt(snapshot, format, max_tokens)
    -> (optional) ContextCompressor.compress_text() if max_tokens set
    -> (optional) ImportanceScorer/decay ranking
    -> return prompt text (str)
```

### Snapshot JSON Schema

See TOOL_REQUEST_SessionMirror.md for full schema. Key fields:

- snapshot_id, version, captured_at, agent_name, platform
- session_chain (list of prior snapshot IDs)
- tasks (completed, in_progress, pending, blocked)
- conversation_summary, key_decisions, working_memory
- files_touched, environment, unfinished_business
- sentiment, urgency, next_session_priority

---

## 3. Error Handling

| Condition | Behavior |
|-----------|----------|
| Missing snapshot | Return None or empty prompt; log warning; raise FileNotFoundError optional |
| Corrupt JSON | Try json repair (strip trailing comma, etc.); if fail, return error message + empty |
| Oversized context | Truncate to max_tokens via ContextCompressor or simple char truncation |
| Storage path missing | Create directory recursively; log if creation fails |
| DevSnapshot not installed | Stub: from_environment() returns {"branch": "unknown", "running_services": []} |
| ContextCompressor not available | Fallback: simple truncation by character count (~4 chars/token estimate) |
| Empty session_data | Capture minimal snapshot (timestamp, agent); valid but sparse |

### Recovery Strategy

- Never crash on restore; always return something (even "No context available")
- Log all errors to stderr or optional logger
- Capture operations: fail fast (no partial writes)

---

## 4. Configuration

### Storage Path

```
D:\BEACON_HQ\MEMORY_CORE_V2\02_SESSION_LOGS\SESSION_MIRRORS\
  <agent_name>\
    mirror_YYYYMMDD_HHMMSS_<hash>.json
  index.json   # quick lookup: agent -> latest, chain refs
```

### Configurable Via

- Environment: SESSIONMIRROR_STORAGE_PATH
- Constructor: SessionMirror(storage_path=...)
- Default: D:\BEACON_HQ\MEMORY_CORE_V2\02_SESSION_LOGS\SESSION_MIRRORS\

### Index Format (index.json)

```json
{
  "FORGE": {"latest": "mirror_20260207_233015_a1b2c3", "count": 12},
  "BOLT": {"latest": "mirror_20260208_090000_d4e5f6", "count": 3},
  "chains": {
    "mirror_20260207_233015_a1b2c3": ["mirror_20260207_140000_x1y2z3"]
  }
}
```

---

## 5. Tool Integration (from BUILD_AUDIT)

| Tool | Integration Type | Used By |
|------|------------------|---------|
| ContextCompressor | Import compress_text() | ContextInjector.generate_compressed |
| ContextPreserver | Import ImportanceScorer | ContextInjector (priority ranking) |
| ContextDecayMeter | Import decay metrics | ContextInjector (at-risk fact prioritization) |
| ContextSynth | Import summarize_file, summarize_project | ContextCapture.from_files |
| DevSnapshot | Import capture methods | ContextCapture.from_environment |
| SessionDocGen | Import parser classes | ContextCapture.from_conversation |
| SessionReplay | Read from DB (optional) | ContextCapture (timeline reconstruction) |

### Integration Contract

- All integrations are optional
- Use try/except ImportError; if absent, use stub or fallback
- No hard dependency on any external tool
- SessionMirror works standalone with reduced fidelity

---

## 6. File Layout

```
SessionMirror/
  sessionmirror.py      # SessionMirror, ContextCapture, ContextInjector
  test_sessionmirror.py
  requirements.txt      # empty or minimal
  README.md
  CHEAT_SHEET.txt
  EXAMPLES.md
  BUILD_COVERAGE_PLAN.md
  BUILD_AUDIT.md
  ARCHITECTURE.md
  branding/
    BRANDING_PROMPTS.md
```

---

*Builder: ATLAS | Team Brain*

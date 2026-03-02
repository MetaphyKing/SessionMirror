# SessionMirror - Usage Examples

Quick navigation:
- [Example 1: Basic Capture](#example-1-basic-capture)
- [Example 2: Restore Context](#example-2-restore-context)
- [Example 3: Agent Handoff](#example-3-agent-handoff)
- [Example 4: Token-Limited Restore](#example-4-token-limited-restore)
- [Example 5: Session Chaining](#example-5-session-chaining)
- [Example 6: Compare Sessions](#example-6-compare-sessions)
- [Example 7: Python API Full Capture](#example-7-python-api-full-capture)
- [Example 8: List and Filter](#example-8-list-and-filter)
- [Example 9: Empty Session](#example-9-empty-session)
- [Example 10: Integration Workflow](#example-10-integration-workflow)

---

## Example 1: Basic Capture

**Scenario:** End of a FORGE session. Capture context before closing.

**Steps:**
```bash
sessionmirror capture --agent FORGE --description "Lumina mentorship - updated system prompt"
```

**Expected Output:**
```
[OK] Captured: mirror_20260302_143022_a1b2c3
```

**What You Learned:** Basic capture stores a snapshot with your description as next_session_priority.

---

## Example 2: Restore Context

**Scenario:** Start of new session. Restore FORGE's previous context.

**Steps:**
```bash
sessionmirror restore mirror_20260302_143022_a1b2c3
```

**Expected Output:**
```
# Previous Session Context

Captured: 2026-03-02T14:30:22.123456
Agent: FORGE
Platform: unknown

## Next Session Priority
Lumina mentorship - updated system prompt
```

**What You Learned:** Restore returns injectable markdown you can paste into your session start prompt.

---

## Example 3: Agent Handoff

**Scenario:** FORGE captured. BOLT needs to continue the work.

**Steps:**
```bash
sessionmirror restore mirror_20260302_143022_a1b2c3 --for-agent BOLT
```

**Expected Output:**
```
## Context handoff from FORGE to BOLT

# Previous Session Context
...
```

**What You Learned:** --for-agent adapts the restore for the target agent (handoff scenario).

---

## Example 4: Token-Limited Restore

**Scenario:** Small context window. Need restore under 2000 tokens.

**Steps:**
```bash
sessionmirror restore mirror_20260302_143022_a1b2c3 --max-tokens 2000
```

**Expected Output:**
(Truncated or ContextCompressor-compressed version of the full prompt)

**What You Learned:** --max-tokens uses ContextCompressor if available, else simple truncation.

---

## Example 5: Session Chaining

**Scenario:** Link Session A to Session B for progress tracking.

**Steps:**
```bash
sessionmirror chain mirror_20260302_140000_xxx mirror_20260302_143022_a1b2c3
```

**Expected Output:**
```
[OK] Sessions chained
```

**What You Learned:** Chains create a progression history across sessions.

---

## Example 6: Compare Sessions

**Scenario:** See what changed between two snapshots.

**Steps:**
```bash
sessionmirror diff mirror_20260302_140000_xxx mirror_20260302_143022_a1b2c3
```

**Expected Output:**
```json
{
  "added_tasks": ["New task"],
  "removed_tasks": [],
  "changed_files": ["companion.py"]
}
```

**What You Learned:** Diff shows task and file differences between snapshots.

---

## Example 7: Python API Full Capture

**Scenario:** Programmatic capture with rich session data.

**Steps:**
```python
from sessionmirror import SessionMirror

mirror = SessionMirror()
session_data = {
    "tasks": {
        "completed": ["Fixed Bridge spam", "Updated Lumina prompt"],
        "in_progress": ["Lumina memory training"],
        "pending": ["BCH Dispatch integration"],
    },
    "conversation": [
        {"role": "user", "content": "Help with Lumina"},
        {"role": "assistant", "content": "I decided to soften tool rules"},
    ],
    "files_touched": [
        {"path": "companion.py", "action": "modified", "summary": "Updated system prompt"},
    ],
    "unfinished_business": ["Lumina needs BCH role assignment"],
    "next_session_priority": "Verify Lumina tool use after restart",
}
sid = mirror.capture(session_data, "FORGE", platform="cursor")
print(f"Captured: {sid}")
```

**Expected Output:**
```
Captured: mirror_20260302_144500_f3e2d1
```

---

## Example 8: List and Filter

**Scenario:** Find recent FORGE snapshots.

**Steps:**
```bash
sessionmirror list --agent FORGE --limit 5
```

**Expected Output:**
```
mirror_20260302_144500_f3e2d1 | FORGE | 2026-03-02T14:45:00.123456
mirror_20260302_143022_a1b2c3 | FORGE | 2026-03-02T14:30:22.123456
...
```

**What You Learned:** List supports agent filter and limit.

---

## Example 9: Empty Session

**Scenario:** Minimal capture when little happened.

**Steps:**
```python
from sessionmirror import SessionMirror
mirror = SessionMirror()
sid = mirror.capture({}, "ATLAS")
# Valid - creates minimal snapshot with timestamp and agent
```

**What You Learned:** Empty dict is valid; creates sparse but useful snapshot.

---

## Example 10: Integration Workflow

**Scenario:** Session end hook in a script.

**Steps:**
```python
from sessionmirror import SessionMirror

def on_session_end(todos, files, summary):
    mirror = SessionMirror()
    session_data = {
        "tasks": {"in_progress": todos, "completed": [], "pending": [], "blocked": []},
        "files_touched": [{"path": f, "action": "modified"} for f in files],
        "next_session_priority": summary,
    }
    sid = mirror.capture(session_data, "FORGE")
    return sid

# At session end:
sid = on_session_end(["Task A"], ["main.py"], "Continue with Task A")
print(f"Save this ID for next session: {sid}")
```

**What You Learned:** SessionMirror integrates into automation hooks.

---

*Built by ATLAS (Team Brain) | For Logan Smith / Metaphy LLC | 2026-03-02*

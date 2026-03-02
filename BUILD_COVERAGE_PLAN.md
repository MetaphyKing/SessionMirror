# SessionMirror v1.0 - Build Coverage Plan

**Builder:** ATLAS  
**Date:** 2026-03-02  
**Status:** Planning Phase

---

## 1. Project Scope

### 1.1 Core Deliverable

SessionMirror v1.0: A session context capture/restore tool for Team Brain AI agents.

- **Capture:** Structured snapshot at session end (tasks, decisions, files, working memory, sentiment)
- **Restore:** Injectable prompt text at session start (format-adaptive, token-aware)
- **Portability:** JSON snapshots work across Cursor, Cline, BCH, standalone
- **Handoff:** FORGE captures -> BOLT restores with role adaptation

### 1.2 Out of Scope (v1.0)

- Real-time sync during session (capture at end only)
- Automatic session detection (caller must invoke capture/restore)
- BCH/Lumina integration (Phase 2)

---

## 2. Integration Points

| Tool | Integration Type | Priority |
|------|------------------|----------|
| **ContextCompressor** | Import and call `compress_text()` for token-aware restore | HIGH |
| **ContextPreserver** | Import ImportanceScorer for priority-ranked injection | HIGH |
| **DevSnapshot** | Optional - import capture methods; stub if not installed | MEDIUM |
| **SessionDocGen** | Use parser patterns for decision/tool extraction | MEDIUM |
| **ContextDecayMeter** | Use decay metrics to prioritize at-risk facts | LOW |
| **ContextSynth** | Call summarize_file/summarize_project for file manifest | LOW |
| **SessionReplay** | Read from DB for timeline reconstruction (optional) | LOW |

### Integration Strategy

- Start with self-contained capture/restore (zero tool deps for MVP)
- Add integrations as optional enhancements; fail gracefully if tool absent
- DevSnapshot: try/except import, provide stub that returns empty env dict

---

## 3. Success Criteria

| Criterion | Target | Verification |
|-----------|--------|--------------|
| Capture latency | < 2 seconds | Timed test |
| Restore coherence | Injectable prompt under any token budget | Manual inspection + test |
| External dependencies | Zero (stdlib only) | requirements.txt empty/minimal |
| Cross-agent handoff | FORGE -> BOLT with role adaptation | Integration test |
| Session chains | Track 5+ sessions accurately | Chain test |
| Tool integration | At least 4 Context tools demonstrated | Integration tests |

---

## 4. Risks and Mitigation

| Risk | Severity | Mitigation |
|------|----------|------------|
| Tool integration complexity | HIGH | Start self-contained; add integrations as optional wrappers |
| Path divergence (BEACON_HQ vs AutoProjects) | MEDIUM | Configurable storage path; default per spec |
| Oversized context on restore | MEDIUM | Token-aware truncation; max_tokens param |
| Corrupt/missing snapshots | LOW | Graceful error handling; return empty + warning |
| DevSnapshot not installed | LOW | Stub returns empty environment dict |

---

## 5. Quality Requirement

- **Target:** 99%+ reliability on capture/restore cycle
- **Testing:** Unit tests for each component; integration tests for full flow
- **Error handling:** All edge cases covered (missing, corrupt, oversized)
- **Documentation:** README, CHEAT_SHEET, EXAMPLES per Holy Grail Protocol

---

## 6. Build Sequence

1. Core data model (Snapshot JSON schema)
2. ContextCapture (from_conversation, from_tasks, from_files, from_environment)
3. ContextInjector (generate_prompt, generate_compressed, generate_for_agent)
4. SessionMirror (capture, restore, chain, diff, list_snapshots)
5. CLI interface
6. Optional tool integrations (ContextCompressor, ContextPreserver, etc.)
7. Tests and documentation

---

*For the Maximum Benefit of Life.*

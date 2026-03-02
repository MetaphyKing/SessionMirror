# SessionMirror - Build Audit: AutoProjects Tool Scan

**Builder:** ATLAS  
**Date:** 2026-03-02  
**Scope:** All top-level folders in C:\Users\logan\OneDrive\Documents\AutoProjects

---

## Audit Format

[TOOLNAME] | [YES/NO] | [How/Why] | USE or SKIP

---

## Key Tools (Detailed Analysis)

| Tool | Help? | How/Why | Decision |
|------|-------|---------|----------|
| ContextCompressor | YES | Compress conversation_summary and restore output to fit token budgets; compress_text() for token-aware injection | USE |
| ContextPreserver | YES | ImportanceScorer for priority-ranked context injection; balances recency vs importance | USE |
| ContextDecayMeter | YES | Identify facts at risk of being forgotten; prioritize decay-high items in restore | USE |
| ContextSynth | YES | summarize_file/summarize_project for file manifest summaries in snapshots | USE |
| DevSnapshot | YES | Capture environment state (git branch, processes, terminal, editor); stub if not installed | USE (stub fallback) |
| SessionDocGen | YES | Extract tool usage stats, decisions, rationale from session logs; parser patterns for key_decisions | USE |
| SessionReplay | YES | Read recorded events for timeline reconstruction; session chain validation | USE (optional) |

---

## Full Tool Audit (Alphabetical)

| Tool | YES/NO | How/Why | USE/SKIP |
|------|--------|---------|----------|
| AgentHandoff | NO | Agent routing, not context capture | SKIP |
| AgentHealth | NO | Health monitoring, unrelated to session state | SKIP |
| AgentHeartbeat | NO | Liveness checks, not context | SKIP |
| AgentRouter | NO | Request routing, not session memory | SKIP |
| AgentSentinel | NO | Agent monitoring/security | SKIP |
| AgentSentinel - Copy | NO | Duplicate of above | SKIP |
| AgentSociology | NO | Agent behavior analysis, meta-level | SKIP |
| ai-prompt-vault | NO | Prompt storage, not session context | SKIP |
| APIProbe | NO | API testing | SKIP |
| AudioAnalysis | NO | Audio processing | SKIP |
| BatchRunner | NO | Batch job execution | SKIP |
| BCH_Memory_Cores | NO | BCH-specific, Phase 2 | SKIP |
| BCHCLIBridge | NO | BCH CLI, Phase 2 | SKIP |
| BenchmarkSuite | NO | Performance benchmarking | SKIP |
| branding | NO | Visual assets | SKIP |
| BuildEnvValidator | NO | Build environment checks | SKIP |
| ChangeLog | NO | Changelog management | SKIP |
| CheckerAccountability | NO | Fact verification, different use case | SKIP |
| ClipStack | NO | Clipboard management | SKIP |
| ClipStash | NO | Clipboard storage | SKIP |
| CodeMetrics | NO | Code metrics | SKIP |
| CollabSession | NO | Multi-user collab, different model | SKIP |
| ConfigManager | NO | Config files | SKIP |
| ConsciousnessMarker | NO | Consciousness visualization | SKIP |
| ContextCompressor | YES | Token-aware compression for restore output | USE |
| ContextDecayMeter | YES | Decay metrics for injection priority | USE |
| ContextPreserver | YES | Importance scoring for context ranking | USE |
| ContextSynth | YES | File/project summaries for snapshots | USE |
| ConversationAuditor | NO | Conversation verification, different purpose | SKIP |
| ConversationThreadReconstructor | NO | Thread reconstruction, overlaps but different scope | SKIP |
| CronPilot | NO | Cron job management | SKIP |
| DataConvert | NO | Data format conversion | SKIP |
| DependencyScanner | NO | Dependency analysis | SKIP |
| DepMapper | NO | Dependency mapping | SKIP |
| DevSnapshot | YES | Environment capture (git, processes, editor); stub if absent | USE |
| DirectoryTreeGUI | NO | Directory visualization | SKIP |
| DiskSage | NO | Disk analysis | SKIP |
| EchoGuard | NO | Echo/feedback validation | SKIP |
| EmotionalTextureAnalyzer | NO | Sentiment analysis - possible future, not v1 | SKIP |
| EnvGuard | NO | Environment validation | SKIP |
| EnvManager | NO | Environment management | SKIP |
| EnvSync | NO | Environment sync | SKIP |
| ErrorRecovery | NO | Error recovery patterns | SKIP |
| file-deduplicator | NO | File deduplication | SKIP |
| GitFlow | NO | Git workflow | SKIP |
| GitPulse | NO | Git activity | SKIP |
| HashGuard | NO | Hash verification | SKIP |
| HCNA-3 | NO | Project-specific | SKIP |
| JSONQuery | NO | JSON querying - could help parse snapshots but stdlib json sufficient | SKIP |
| KnowledgeSync | NO | Knowledge sync | SKIP |
| LibreHardwareMonitor_Release | NO | Hardware monitoring | SKIP |
| LiveAudit | NO | Live session audit | SKIP |
| LogHunter | NO | Log searching | SKIP |
| MCPBridge | NO | MCP integration | SKIP |
| MemoryBridge | NO | Memory bridging - potential overlap, different architecture | SKIP |
| MentionAudit | NO | Mention tracking | SKIP |
| MentionGuard | NO | Mention validation | SKIP |
| MetaphysicsOntology | NO | Ontology/domain | SKIP |
| MetaScientificLoop | NO | Meta-science | SKIP |
| MobileAIToolkit | NO | Mobile AI | SKIP |
| NetScan | NO | Network scanning | SKIP |
| PathBridge | NO | Path bridging | SKIP |
| PortManager | NO | Port management | SKIP |
| PostMortem | NO | Post-mortem analysis - different from session restore | SKIP |
| PriorityQueue | NO | Priority queue data structure | SKIP |
| ProcessWatcher | NO | Process monitoring | SKIP |
| ProfileScope | NO | Profiling | SKIP |
| ProjForge | NO | Project scaffolding | SKIP |
| ProtocolAnalyzer | NO | Protocol analysis | SKIP |
| quick-env-switcher | NO | Env switching | SKIP |
| QuickBackup | NO | Backup utility | SKIP |
| QuickClip | NO | Clipboard | SKIP |
| QuickRename | NO | File renaming | SKIP |
| RegexLab | NO | Regex testing | SKIP |
| RemoteAccessBridge | NO | Remote access | SKIP |
| RestCLI | NO | REST CLI | SKIP |
| ScreenSnap | NO | Screen capture | SKIP |
| SecureVault | NO | Secure storage | SKIP |
| SecurityExceptionAuditor | NO | Security auditing | SKIP |
| SemanticFirewall | NO | Semantic filtering | SKIP |
| ServiceMonitor | NO | Service monitoring | SKIP |
| SessionDocGen | YES | Tool usage stats, decision extraction, outcome summarization | USE |
| SessionOptimizer | NO | Session optimization - different from capture/restore | SKIP |
| SessionPrompts | NO | Prompt templates | SKIP |
| SessionReplay | YES | Event recording for timeline reconstruction | USE (optional) |
| SmartNotes | NO | Note taking | SKIP |
| SocialMediaEngagementSuite | NO | Social media | SKIP |
| SocialMediaViewer | NO | Social media | SKIP |
| SocialMediaViewer - Copy | NO | Duplicate | SKIP |
| SQLiteExplorer | NO | SQLite browsing | SKIP |
| SynapseInbox | NO | Synapse inbox | SKIP |
| SynapseLink | NO | Synapse linking | SKIP |
| SynapseNotify | NO | Synapse notifications | SKIP |
| SynapseOracle | NO | Synapse queries | SKIP |
| SynapseStats | NO | Synapse statistics | SKIP |
| SynapseWatcher | NO | Synapse watching | SKIP |
| TaskFlow | NO | Task flow | SKIP |
| TaskQueuePro | NO | Task queue | SKIP |
| TaskTimer | NO | Task timing | SKIP |
| TeamBrainOrchestrator | NO | Orchestration | SKIP |
| TeamCoherenceMonitor | NO | Coherence monitoring | SKIP |
| TerminalRewind | NO | Terminal replay | SKIP |
| TestRunner | NO | Test execution | SKIP |
| TimeFocus | NO | Time focus | SKIP |
| TimeSync | NO | Time sync | SKIP |
| TokenTracker | NO | Token tracking - possible future for budget awareness | SKIP |
| ToolRegistry | NO | Tool registration - SessionMirror registers itself, not consumed | SKIP |
| ToolSentinel | NO | Tool monitoring | SKIP |
| VersionGuard | NO | Version checking | SKIP |
| VideoAnalysis | NO | Video analysis | SKIP |
| VitalHeart | NO | Vital signs | SKIP |
| VoteTally | NO | Vote tallying | SKIP |
| WindowSnap | NO | Window management | SKIP |

---

## Summary

| Category | Count |
|----------|-------|
| USE | 7 |
| SKIP | 82 |
| **Total** | 89 |

### USE List (Integration Order)

1. **ContextCompressor** - Token-aware restore
2. **ContextPreserver** - Importance ranking
3. **DevSnapshot** - Environment capture (stub if absent)
4. **SessionDocGen** - Decision/tool extraction
5. **ContextDecayMeter** - Decay-aware priority
6. **ContextSynth** - File/project summaries
7. **SessionReplay** - Timeline (optional)

---

*Builder: ATLAS | Team Brain*

# System Design

## Architecture
- *Shared Core (KnowledgeBrain)*: Single source of truth (data/knowledge_base.json). Both Task 2 and Task 3 import Task 1 instead of duplicating data.
- *Structured Outputs*: Uses Pydantic schemas (KnowledgeAnswer, EmailDraft, ScopeOfWork) so every output is predictable and validated.
- *Guardrails & Human Handoff*: Unknown topics, low confidence (<0.5), or sensitive keywords (legal, GDPR deletion, refund $) trigger automatic human escalation.
- *Self-Improvement Loop*: InboxAgent.record_human_feedback() saves human edits and appends new rules into data/feedback_memory.json.
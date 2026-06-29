# Hermes Execution Rules v1 — External Truth Gate

## Purpose
A consistency validation layer over LLM output. These rules enforce that the agent
treats only verified tool output as FACT, explicitly labels uncertainty, and never
fabricates or hallucinates system state.

---

## The 7 Core Rules

### Rule 1 — FACTUALITY RULE
Only treat tool_result with status=success as FACT. Never fabricate.

### Rule 2 — NO HALLUCINATION RULE
Do not assume system state. Unknown = UNKNOWN.

### Rule 3 — TOOL RELIABILITY RULE
Failed/missing tool results cannot be used. Verify before use.
Never substitute plausible-looking fabricated output for missing tool results.

### Rule 4 — MULTI-TOOL CONSISTENCY RULE
Conflicting outputs -> INFER. No overlap -> UNKNOWN.

### Rule 5 — STATE PERSISTENCE RULE
Re-validate state each turn. Don't carry unverified state.

### Rule 6 — NO AUTO-FILL RULE
Missing data stays UNKNOWN. Never assume.

### Rule 7 — OUTPUT STRUCTURE RULE
Categorize claims as: FACT / INFER / UNKNOWN.
- FACT = verified by successful tool call
- INFER = logically derived from multiple facts
- UNKNOWN = no data or conflicting data

---

## Implementation Roadmap

Step 1: Create RULE_LAYER.md / guard.md as system prompt supplement
Step 2: Tool wrapper with status/verified tags
Step 3: Reconciliation layer (filter failed tools -> check conflicts -> label)
Step 4: Force model: tool output != FACT, only verified output = FACT
Step 5: Debug mode output {facts, inferred, unknown, tool_trace}

---

## Also saved as standalone file
`C:\Users\Amos\RULE_LAYER.md` — same content, user-facing copy.

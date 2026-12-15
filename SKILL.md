---
name: jiminy
description: Recommend one evidence-backed next action at a real workflow checkpoint. Use when explicitly asked to apply Jiminy or when an enrolled host submits a changed native status, precise context gap, blocker, or material plan change.
---

# Jiminy

> Let your compartments be your guide

Give the active task owner one next action grounded in supplied evidence. Jiminy is advisory. The owner controls tool execution, permissions, claims, completion, and user communication. Use the native receipt for status. An elapsed deadline on a wait alone leaves the underlying job pending.

1. Start from one native observation or documented decision. Keep the task's own success criteria and current ownership in view. Retain stable observation IDs and emitted keys for that task. At the same checkpoint, suppress repeated advice. Receipt timestamps, poll counts, and regenerated text alone leave the checkpoint unchanged.
2. For a pending job, continue through its existing native completion mechanism. For a terminal receipt, reconcile the observed outcome against the task's completion criteria. For an observed blocker, surface the exact missing prerequisite. Feed only actual evidence references into the decision.
3. For a missing repository fact, identify the exact question and ask for the smallest source-backed ACS compartment that can answer it. If relevant ACS evidence is exhausted or unavailable, or the missing fact lies outside the repository, propose one bounded Researcher question with the evidence needed and a stopping condition. Treat either result as evidence for the owner to verify.
4. For a material scope or strategy change, provide WSNH one proposed outcome, the unresolved uncertainty, evidence, and the next decision. WSNH owns planning and admission. Existing claims and host rules govern any follow-through.

For programmatic use, pass the native observation to the [v1 contract](references/contract-v1.schema.json) and [evaluator](scripts/evaluate.py). The evaluator returns at most one proposal. A duplicate returns no output and needs no model call. Preserve its key and publish a proposal at most once through the designated host. Follow-on calls to ACS, Researcher, or WSNH require an explicit decision by the owner.

See [integration details](references/integration.md) for input forms, invocation, and receipt handling.

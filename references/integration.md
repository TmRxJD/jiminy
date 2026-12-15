# Jiminy v1 integration

Run `python -I -B <jiminy>/scripts/evaluate.py` on one JSON request from standard input. Exit 0 with empty stdout represents logical `null`. Exit 0 with one JSON line is an advisory proposal. Exit 2 with stderr and no stdout indicates a malformed request. The pure function is `evaluate(request)`. The CLI and function require only Python 3 and its standard library.

The [schema](contract-v1.schema.json) defines `request` and `advice` under `$defs`. Supply only native evidence references such as receipt IDs, explicit result paths, or source locations. Supply a stable semantic observation ID namespaced to the actual task and native job. Reuse it across equivalent checkpoints and use a new one for a material change within the same state. Normalize identifiers in the host, from data it already observes. Receipt time or presentation churn alone does not change the observation. Keep transport timeouts separate from terminal job receipts. For a terminal task indicate the native outcome explicitly.

For example:

```json
{"version":1,"observed":{"id":"task-a/job-b/progress-7","state":"pending","evidence":["job-b/status/progress-7"]},"seen":[]}
```

The proposal has an `action`, `key`, and the same evidence references. A terminal, blocker, plan change or context proposal also includes its corresponding `outcome`, `blocker`, `plan`, or `gap`. Persist `key` when advice is delivered, feed previously delivered keys back in `seen`, and serialize the publication per task or deduplicate atomically in its existing store. The next equivalent observation then returns empty stdout even if the receipt reference differs. Changed pending progress and the terminal receipt remain eligible for separate advice. When evaluating an unrelated task, start with that task's own prior keys.

| Observation | Action | Evidence needed |
| --- | --- | --- |
| `pending` | `wait` | Existing native job or wait receipt |
| `terminal` | `reconcile` | Native terminal receipt plus explicit `outcome` |
| `blocked` | `surface_blocker` | Recorded gating condition plus exact `blocker` |
| `context_missing`, repository, ACS untried | `inspect_acs` | One exact repository question and relevant existing evidence |
| `context_missing`, repository, ACS exhausted or outside-repository evidence | `research` | One residual question, evidence needed, stopping condition, and ACS disposition evidence when applicable |
| `plan_change` | `handoff_wsnh` | Material scope or strategy change, proposed outcome, unresolved uncertainty, and next decision |

A bounded context request looks like this:

```json
{
  "version": 1,
  "observed": {
    "id": "task-a/context/sdk-build-authority",
    "state": "context_missing",
    "evidence": ["notes/sdk-loader.md:24"],
    "gap": {
      "kind": "repository",
      "acs": "untried",
      "question": "Which exact loader field selects the SDK build?",
      "evidence_needed": "The active loader source and one matching fixture.",
      "stop_when": "Cite the selection check and fixture field or report the exact missing source."
    }
  },
  "seen": []
}
```

Use `acs: "exhausted"` with a source-backed lookup result or an observed availability blocker when a repository question remains unresolved. `kind: "evidence"` applies when the question is outside repository context and has no `acs` property. An ACS or Researcher result returns to the task owner with evidence and any unresolved gap. WSNH receives only the supplied `plan` and evidence and handles planning under its own claim rules.

The evaluator holds no run state. The host retains the native receipt, deduplication state, and authority to decide whether to act. Integrations may pass a proposed action to the owner through their existing channel. A proposal never declares success or calls another service.

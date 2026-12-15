# Jiminy — Let the Evidence Be Your Guide

You check the status of a file import, and the status request times out.

Did the import fail, or did you just stop waiting for an answer?

The import's own status can settle that question.

Jiminy takes one observation like that and proposes one next action.

If the import is still running, use its existing wait mechanism.

If it has finished, check what it produced against what the task required.

If something really is blocked, say what evidence or prerequisite would let the owner move forward.

## See what Jiminy does with the import

Save this observation as `observation.json` in the repository root.

```json
{
  "version": 1,
  "observed": {
    "id": "inventory/import-42/progress-3",
    "state": "pending",
    "evidence": ["import-42/progress-3"]
  },
  "seen": []
}
```

Pass the file to the evaluator on standard input using a POSIX shell or Windows Command Prompt.

```sh
python -I -B scripts/evaluate.py < observation.json
```

The evaluator returns a JSON proposal with action `wait`.

What happens if you see the same checkpoint again?

Add the proposal's `key` to `seen`, submit it again, and the evaluator emits nothing.

A material change gets a new stable observation ID so Jiminy can advise on what actually changed.

Python 3 and its standard library are sufficient.

For manual use, read [SKILL.md](SKILL.md) or install its folder and supporting files through your agent client, then bring Jiminy an observation and the evidence behind it.

The [integration reference](references/integration.md) gives the input formats and exit codes.

Run the local checks with `python -B -m unittest discover -s tests`.

## When the checkpoint calls for more

Did the result meet the task's criteria? Verified [Kritic](https://github.com/TmRxJD/kritic) findings give the owner evidence when reconciling a terminal receipt.

Where does the behavior live? [Ungrep](https://github.com/TmRxJD/ungrep) can narrow a Rust repository question with source-backed architecture observations.

Does the observation change the plan? [WSNH](https://github.com/TmRxJD/wsnh) helps the owner decide the revised scope and approach.

Does the question need evidence beyond the repository? [Researcher](https://github.com/TmRxJD/researcher) can answer the bounded question with citations.

Why is the checkpoint surprising? [2mp](https://github.com/TmRxJD/2mp) helps test competing explanations with a small check that can distinguish them.

What happens if the user interrupts or the worker reaches a closeout? [Session Discipline](https://github.com/TmRxJD/session-discipline) helps the owner carry forward the evidence and the proposed action.

The companion skills are optional.

Jiminy proposes an action and leaves decisions, tool calls, and follow-through with the task owner.

Licensed under [Apache-2.0](LICENSE).

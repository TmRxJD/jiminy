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

For manual use, read [SKILL.md](SKILL.md) or install the skill below, then bring Jiminy an observation and the evidence behind it.

The [integration reference](references/integration.md) gives the input formats and exit codes.

Run the local checks with `python -B -m unittest discover -s tests`.

## Install Jiminy

1. Pick the install folder for your host. Here `~` means your home folder on Linux and your user profile folder on Windows.

   | Host | Install folder | Verify in a new session |
   | --- | --- | --- |
   | [Codex](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills/jiminy` | Find `jiminy` in `/skills` or type `$jiminy`. |
   | [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/jiminy` | Find `jiminy` in `/skills` or type `/jiminy`. |
   | [Hermes](https://hermesagent.com/docs/user-guide/features/skills) | `<active Hermes home>/skills/jiminy` | Check `hermes skills list`, then type `/jiminy` in chat. |

   The [Hermes home](https://hermesagent.com/docs/user-guide/profiles) is usually `~/.hermes` for the default profile or `~/.hermes/profiles/<profile>` for a named profile. Use the profile's actual `HERMES_HOME` if customized. For a named profile, check with `hermes -p <profile> skills list`. If Hermes runs in WSL, use its Linux home.

2. Create the parent `skills` folder if needed. If the skill is already installed, keep your existing copy. For a fresh install, run this in your terminal and replace `INSTALL_FOLDER` with the full path from the table.

   ```sh
   git clone --branch main https://github.com/TmRxJD/jiminy.git "INSTALL_FOLDER"
   ```

   You can also [download the repository as a ZIP](https://github.com/TmRxJD/jiminy/archive/refs/heads/main.zip). Extract the repository contents directly into the install folder so `SKILL.md` sits directly in `skills/jiminy/`. Keep `references/`, `scripts/`, and `tests/` next to `SKILL.md`.

3. Open a new session in the same host or profile and check the skill using the table.

To update an unmodified clone of this repository, run `git pull --ff-only origin main` from the installed folder. For a ZIP install or a customized copy, download the new version into a separate folder, compare the files, and merge any changes you want to keep.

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

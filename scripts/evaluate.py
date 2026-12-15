"""Evaluate one native Jiminy observation with the Python standard library."""

import hashlib
import json
import re
import sys


CONTEXT_FIELDS = {"kind", "question", "evidence_needed", "stop_when"}
PLAN_FIELDS = {"proposed_outcome", "uncertainty", "next_decision"}
STATE_FIELDS = {
    "pending": set(),
    "terminal": {"outcome"},
    "blocked": {"blocker"},
    "context_missing": {"gap"},
    "plan_change": {"plan"},
}
ACTIONS = {
    "pending": "wait",
    "terminal": "reconcile",
    "blocked": "surface_blocker",
    "plan_change": "handoff_wsnh",
}


def fields(value, expected, label):
    if not isinstance(value, dict) or value.keys() != expected:
        raise ValueError(f"{label} must contain exactly {', '.join(sorted(expected))}")


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def checked_text(value, label):
    if not nonblank(value):
        raise ValueError(f"{label} must be a nonblank string")


def checked_list(value, predicate, label, *, nonempty=False):
    if (
        not isinstance(value, list)
        or (nonempty and not value)
        or any(not predicate(item) for item in value)
        or len(value) != len(set(value))
    ):
        raise ValueError(f"{label} must be a list of distinct valid strings")


def context_action(gap):
    kind = gap.get("kind") if isinstance(gap, dict) else None
    if kind == "repository":
        fields(gap, CONTEXT_FIELDS | {"acs"}, "repository gap")
        if gap["acs"] not in ("untried", "exhausted"):
            raise ValueError("repository gap acs must be untried or exhausted")
    elif kind == "evidence":
        fields(gap, CONTEXT_FIELDS, "evidence gap")
    else:
        raise ValueError("gap kind must be repository or evidence")

    for key in ("question", "evidence_needed", "stop_when"):
        checked_text(gap[key], f"gap {key}")
    if kind == "repository" and gap["acs"] == "untried":
        return "inspect_acs"
    return "research"


def evaluate(request):
    """Return one advice object or None. Raise ValueError for an invalid request."""
    fields(request, {"version", "observed", "seen"}, "request")
    if type(request["version"]) not in (int, float) or request["version"] != 1:
        raise ValueError("version must be 1")
    checked_list(
        request["seen"],
        lambda key: isinstance(key, str) and re.fullmatch(r"[0-9a-f]{64}", key),
        "seen",
    )

    observed = request["observed"]
    state = observed.get("state") if isinstance(observed, dict) else None
    if not isinstance(state, str) or state not in STATE_FIELDS:
        raise ValueError("observed state is unsupported")
    details = STATE_FIELDS[state]
    fields(observed, {"id", "state", "evidence"} | details, "observed")
    checked_text(observed["id"], "observed id")
    checked_list(observed["evidence"], nonblank, "observed evidence", nonempty=True)

    if state == "context_missing":
        action = context_action(observed["gap"])
    else:
        action = ACTIONS[state]
        if state == "terminal" and observed["outcome"] not in (
            "succeeded", "failed", "cancelled"
        ):
            raise ValueError("terminal outcome must be succeeded, failed or cancelled")
        if state == "blocked":
            checked_text(observed["blocker"], "observed blocker")
        if state == "plan_change":
            fields(observed["plan"], PLAN_FIELDS, "plan")
            for key in sorted(PLAN_FIELDS):
                checked_text(observed["plan"][key], f"plan {key}")

    identity = json.dumps([1, observed["id"], state, action, observed.get("outcome")])
    key = hashlib.sha256(identity.encode("ascii")).hexdigest()
    if key in request["seen"]:
        return None
    return {
        "version": 1,
        "action": action,
        "key": key,
        "evidence": observed["evidence"],
        **{field: observed[field] for field in details},
    }


def unique_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON member {key}")
        result[key] = value
    return result


def main():
    try:
        advice = evaluate(json.load(sys.stdin, object_pairs_hook=unique_members))
    except (ValueError, RecursionError) as error:
        print(f"jiminy: {error}", file=sys.stderr)
        return 2
    if advice is not None:
        print(json.dumps(advice, separators=(",", ":"), sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())

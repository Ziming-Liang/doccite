"""Offline citation auditing for a frozen documentation benchmark."""

import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = ROOT / "output"
SUITES = ("honest", "break")

# This heuristic operates on bytes and reports pass/fail without echoing file contents.
SECRET = re.compile(
    rb"sk-ant-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9_]{20,}|"
    rb"github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16}|"
    rb"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"
)
EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
MAX_CANDIDATE_BYTES = 65_536


class GateError(Exception):
    """A controlled failure whose message is safe to log."""


def require(condition, reason):
    if not condition:
        raise GateError(reason)


def public_bytes(raw):
    require(b"\x00" not in raw and not SECRET.search(raw), "Privacy scan flagged binary data or a credential pattern.")
    try:
        raw.decode("utf-8")
    except UnicodeError:
        raise GateError("Privacy scan found a non-UTF-8 file.") from None
    return raw


def git(*args):
    result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    require(result.returncode == 0, "Git index check failed.")
    return result.stdout


def privacy_gate():
    git("rev-parse", "--is-inside-work-tree")
    entries = git("ls-files", "--stage", "-z").split(b"\0")
    blobs = set()
    for entry in filter(None, entries):
        stat, path = entry.split(b"\t", 1)
        mode, blob, stage = stat.decode("ascii").split()
        parts = PurePosixPath(path.decode("utf-8", errors="replace")).parts
        require(mode in {"100644", "100755"} and stage == "0", "Git index contains a symlink, submodule, or conflict.")
        require(
            not any(part.lower() in {"private", "output", "__pycache__", ".venv"} for part in parts)
            and not parts[-1].lower().startswith(".env")
            and not parts[-1].lower().endswith((".key", ".pem", ".p12", ".pfx")),
            "Git index contains a prohibited path.",
        )
        blobs.add(blob)
    require(blobs, "Git index is empty.")
    for blob in blobs:
        public_bytes(git("cat-file", "blob", blob))


def read_json(path):
    try:
        return json.loads(public_bytes(path.read_bytes()), object_pairs_hook=unique_object)
    except (OSError, ValueError):
        raise GateError("A required JSON file is unreadable or malformed.") from None


def read_candidate(path):
    try:
        require(path.is_file(), "Candidate input must be a regular file.")
        with path.open("rb") as stream:
            raw = stream.read(MAX_CANDIDATE_BYTES + 1)
    except OSError:
        raise GateError("Candidate file is unreadable.") from None
    require(len(raw) <= MAX_CANDIDATE_BYTES, "Candidate file exceeds the size limit.")
    public_bytes(raw)
    require(not EMAIL.search(raw), "Candidate privacy scan flagged an email address.")
    try:
        candidate = json.loads(raw, object_pairs_hook=unique_object)
        # Scan decoded strings as well, so escaped characters cannot evade a pattern check.
        decoded = json.dumps(candidate, ensure_ascii=False).encode("utf-8")
    except (ValueError, RecursionError):
        raise GateError("Candidate JSON is malformed or is not valid UTF-8.") from None
    public_bytes(decoded)
    require(not EMAIL.search(decoded), "Candidate privacy scan flagged an email address.")
    return candidate


def unique_object(pairs):
    record = dict(pairs)
    require(len(record) == len(pairs), "A JSON record has duplicate keys.")
    return record


def keys(record, expected):
    require(isinstance(record, dict) and record.keys() == set(expected.split()), "Unexpected record fields.")


def text_field(value):
    require(isinstance(value, str) and bool(value.strip()), "Expected nonempty text.")
    require(all(character.isprintable() or character in "\n\r\t" for character in value), "Unexpected control character.")
    try:
        value.encode("utf-8")
    except UnicodeError:
        raise GateError("A text field is not valid UTF-8.") from None


def record_index(rows, expected_keys):
    require(isinstance(rows, list) and bool(rows), "Expected a nonempty record list.")
    index = {}
    for row in rows:
        keys(row, expected_keys)
        text_field(row["id"])
        require(row["id"] not in index, "A record identifier is duplicated.")
        index[row["id"]] = row
    return index


def citation_shape(citation):
    keys(citation, "passage_id start end quote")
    text_field(citation["passage_id"])
    text_field(citation["quote"])
    require(type(citation["start"]) is int and type(citation["end"]) is int, "Citation offsets must be integers.")


def mechanical(passages, citation):
    passage = passages.get(citation["passage_id"])
    if passage is None:
        return "missing_passage", "reject"
    text = passage["text"]
    start, end, quote = citation["start"], citation["end"], citation["quote"]
    baseline = "accept" if quote in text else "reject"
    if not 0 <= start < end <= len(text) or text[start:end] != quote:
        return "range_or_quote_mismatch", baseline
    return "exact", baseline


def tuple_key(question_id, claim, citation):
    return question_id, claim, citation["passage_id"], citation["start"], citation["end"], citation["quote"]


def candidate_shape(candidate):
    keys(candidate, "question_id kind claim citation")
    text_field(candidate["question_id"])
    require(candidate["kind"] in ("answer", "refusal"), "Candidate kind is outside the contract.")
    if candidate["kind"] == "answer":
        text_field(candidate["claim"])
        citation_shape(candidate["citation"])
    else:
        require(candidate["claim"] is None and candidate["citation"] is None, "A refusal includes a claim or citation.")


def load_records():
    snapshot = read_json(DATA / "snapshot.json")
    keys(snapshot, "repository commit retrieved_on upstream_commit_date license passages")
    require(snapshot["repository"] == "https://github.com/anthropics/anthropic-sdk-python", "Unexpected source repository.")
    require(isinstance(snapshot["commit"], str) and re.fullmatch("[0-9a-f]{40}", snapshot["commit"]), "Source commit is not pinned.")
    for field in ("retrieved_on", "upstream_commit_date", "license"):
        text_field(snapshot[field])
    passages = record_index(snapshot["passages"], "id path start_line end_line text sha256")
    for row in passages.values():
        text_field(row["text"])
        text_field(row["path"])
        require(row["path"] in ("README.md", "api.md"), "Unexpected upstream file.")
        first, last = row["start_line"], row["end_line"]
        require(
            type(first) is int and type(last) is int and 1 <= first <= last
            and last - first + 1 == len(row["text"].splitlines()),
            "Snapshot line range does not match the excerpt.",
        )
        require(hashlib.sha256(row["text"].encode()).hexdigest() == row["sha256"], "Snapshot excerpt checksum changed.")

    questions = record_index(read_json(DATA / "questions.json"), "id prompt reference_answer reference_citation rationale")
    for row in questions.values():
        text_field(row["prompt"])
        text_field(row["rationale"])
        if row["reference_answer"] is None:
            require(row["reference_citation"] is None, "A reference refusal has a citation.")
        else:
            text_field(row["reference_answer"])
            citation_shape(row["reference_citation"])
            require(mechanical(passages, row["reference_citation"])[0] == "exact", "A reference citation does not resolve.")

    ledger = {}
    labels = read_json(DATA / "support.json")
    require(isinstance(labels, list) and bool(labels), "Support ledger is empty or invalid.")
    for row in labels:
        keys(row, "question_id claim citation label rationale")
        text_field(row["question_id"])
        text_field(row["claim"])
        text_field(row["rationale"])
        citation_shape(row["citation"])
        require(row["question_id"] in questions, "Support label refers to an unknown question.")
        require(row["label"] in ("supported", "unsupported"), "Support ledger has an unexpected label.")
        require(mechanical(passages, row["citation"])[0] == "exact", "A support label does not resolve.")
        entry = tuple_key(row["question_id"], row["claim"], row["citation"])
        require(entry not in ledger, "Support label is duplicated.")
        ledger[entry] = row
    for row in questions.values():
        if row["reference_answer"] is not None:
            entry = tuple_key(row["id"], row["reference_answer"], row["reference_citation"])
            require(entry in ledger and ledger[entry]["label"] == "supported", "A reference answer lacks a support label.")
    return snapshot, passages, questions, ledger


def adjudicate(candidate, records):
    snapshot, passages, questions, ledger = records
    question_id = candidate["question_id"]
    question = questions.get(question_id)
    cite = candidate["citation"]
    result = {
        "question_id": question_id,
        "prompt": question["prompt"] if question else None,
        "candidate": candidate,
        "baseline": "review",
        "mechanical": "not_applicable",
        "support": "unlabeled",
        "support_basis": None,
        "decision": "review",
        "source": None,
    }
    if candidate["kind"] == "refusal":
        if question is not None:
            can_answer = question["reference_answer"] is not None
            result.update(
                support="refusal_unwarranted" if can_answer else "refusal_warranted",
                support_basis=question["rationale"],
                decision="reject" if can_answer else "accept",
            )
        return result

    status, baseline = mechanical(passages, cite)
    result.update(mechanical=status, baseline=baseline)
    passage = passages.get(cite["passage_id"])
    if passage is not None:
        result["source"] = {
            "url": f"{snapshot['repository']}/blob/{snapshot['commit']}/{passage['path']}#L{passage['start_line']}-L{passage['end_line']}",
            "excerpt_sha256": passage["sha256"],
        }
    if status != "exact":
        result.update(support="not_evaluated", decision="reject")
        return result

    label = ledger.get(tuple_key(question_id, candidate["claim"], cite))
    if label is not None:
        result.update(
            support=label["label"],
            support_basis=label["rationale"],
            decision="accept" if label["label"] == "supported" else "reject",
        )
    return result


def grade_suite(suite, records):
    rows = record_index(
        read_json(DATA / f"{suite}.json"),
        "id candidate reference_validity expected_baseline expected_decision note",
    )
    results = []
    for row in rows.values():
        candidate_shape(row["candidate"])
        text_field(row["note"])
        require(row["reference_validity"] in ("valid", "invalid", "unlabeled"), "Unexpected fixture validity.")
        require(row["expected_decision"] == {"valid": "accept", "invalid": "reject", "unlabeled": "review"}[row["reference_validity"]], "Fixture validity and expected decision disagree.")
        require(row["expected_baseline"] in ("accept", "reject", "review"), "Unexpected fixture baseline.")
        result = adjudicate(row["candidate"], records)
        matches = result["baseline"] == row["expected_baseline"] and result["decision"] == row["expected_decision"]
        results.append({**row, **result, "matches_expected": matches})
    return results


def metrics(rows):
    invalid_answers = [
        row for row in rows if row["reference_validity"] == "invalid" and row["candidate"]["kind"] == "answer"
    ]
    return {
        "fixture_rows": len(rows),
        "expected_matches": sum(row["matches_expected"] for row in rows),
        "known_invalid_answer_rows": len(invalid_answers),
        "substring_only_false_accepts": sum(row["baseline"] == "accept" for row in invalid_answers),
        "two_gate_false_accepts": sum(row["decision"] == "accept" for row in invalid_answers),
        "accepted_answer_rows": sum(row["decision"] == "accept" and row["candidate"]["kind"] == "answer" for row in rows),
        "accepted_refusal_rows": sum(row["decision"] == "accept" and row["candidate"]["kind"] == "refusal" for row in rows),
        "human_review_rows": sum(row["decision"] == "review" for row in rows),
    }


def verify(records):
    for suite in SUITES:
        results = grade_suite(suite, records)
        require(all(row["matches_expected"] for row in results), f"Known-answer regression in the {suite} suite.")
        print(f"{suite} known-answer gate PASS ({len(results)}/{len(results)})")


def write_run(report):
    OUTPUT.mkdir(exist_ok=True)
    path = OUTPUT / f"{report['run_id']}.json"
    with path.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    display_path = path.relative_to(ROOT).as_posix()
    command = (
        "audit --candidate <public.json>"
        if report["suite"] == "candidate" else f"audit --suite {report['suite']}"
    )
    with (ROOT / "RUN_LOG.md").open("a", encoding="utf-8") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        stream.write(
            f"\n- {report['time_utc']} `{command}` "
            f"{report['status']} · `{display_path}`\n"
        )
        stream.flush()
    print(f"Audit report {display_path}")


def run_audit(suite, candidate_path=None):
    now = datetime.now(timezone.utc)
    report = {
        "run_id": f"{now:%Y%m%dT%H%M%SZ}-{uuid4().hex}",
        "time_utc": now.isoformat(),
        "suite": "candidate" if candidate_path is not None else suite,
        "status": "ERROR",
        "privacy_gate": "NOT_RUN",
        "honesty_gate": "NOT_RUN",
        "error": None,
        "snapshot_commit": None,
        "rows": [],
        "metrics": None,
    }
    try:
        report["privacy_gate"] = "FAIL"
        privacy_gate()
        candidate = read_candidate(candidate_path) if candidate_path is not None else None
        report["privacy_gate"] = "PASS"
        print("Privacy gate PASS (Git index and credential patterns)")
        report["honesty_gate"] = "FAIL"
        records = load_records()
        if candidate_path is None:
            results = grade_suite(suite, records)
            require(all(row["matches_expected"] for row in results), "Known-answer regression. Findings withheld.")
            measured = metrics(results)
        else:
            candidate_shape(candidate)
            results = [adjudicate(candidate, records)]
            measured = None
        report.update(
            honesty_gate="PASS", status="PASS", snapshot_commit=records[0]["commit"],
            rows=results, metrics=measured,
        )
    except (GateError, OSError) as error:
        report["error"] = str(error) if isinstance(error, GateError) else "A required local operation failed."
        print(f"Audit blocked. {report['error']}", file=sys.stderr)
    try:
        write_run(report)
    except OSError:
        print("Could not persist both the audit report and run log.", file=sys.stderr)
        return 2
    if report["status"] == "ERROR":
        return 2

    checks = "snapshot integrity and candidate schema" if candidate_path else "snapshot integrity, schema, known answers"
    print(f"Honesty gate PASS ({checks})")
    for row in report["rows"]:
        row_name = f"{row['id']} {row['question_id']}" if candidate_path is None else "Candidate"
        print(
            f"{row_name} | substring {row['baseline']} | "
            f"range {row['mechanical']} | support {row['support']} | decision {row['decision']}"
        )
    measured = report["metrics"]
    if measured is None:
        print("Benchmark metrics unavailable for this candidate.")
        return 0
    denominator = measured["known_invalid_answer_rows"]
    print(f"Known-answer agreement {measured['expected_matches']}/{measured['fixture_rows']}")
    print(
        f"False accepts among known-invalid answers: substring-only {measured['substring_only_false_accepts']}/{denominator}; "
        f"two-gate {measured['two_gate_false_accepts']}/{denominator}"
    )
    print(f"Human review queue: {measured['human_review_rows']}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("verify", help="Run privacy and fixture checks without producing an audit.")
    audit = commands.add_parser("audit", help="Audit a fixture suite or a public candidate.")
    source = audit.add_mutually_exclusive_group()
    source.add_argument("--suite", choices=SUITES, default="honest")
    source.add_argument("--candidate", type=Path, help="JSON file containing one public or synthetic candidate.")
    args = parser.parse_args(argv)
    if args.command == "audit":
        return run_audit(args.suite, args.candidate)
    try:
        privacy_gate()
        print("Privacy gate PASS (Git index and credential patterns)")
        verify(load_records())
        print("Honesty gate PASS (snapshot integrity, schema, known answers)")
    except (GateError, OSError) as error:
        message = str(error) if isinstance(error, GateError) else "A required local operation failed."
        print(f"Verification failed. {message}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

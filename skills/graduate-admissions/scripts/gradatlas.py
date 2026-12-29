"""Validate and analyze local GradAtlas records using only Python 3.11+."""
import argparse
from datetime import date, datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from uuid import NAMESPACE_URL, uuid5

SCHEMAS = Path(__file__).resolve().parents[1] / "assets" / "schemas"
KINDS = ("applicant", "program", "cost", "comparison", "tracker")
OFFICIAL = {"officially_verified", "verified_with_qualification"}
SUBMITTED = {"submitted", "awaiting_decision", "admitted", "rejected",
             "waitlisted", "offer_accepted", "offer_declined"}


def strict_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"invalid JSON number: {value}")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), parse_float=Decimal,
                      parse_constant=reject_constant, object_pairs_hook=strict_pairs)


def schema_errors(value, rule, at="$"):
    """Evaluate the vocabulary used by the bundled schemas."""
    if "anyOf" in rule:
        if all(schema_errors(value, option, at) for option in rule["anyOf"]):
            return [f"{at}: invalid value"]
        return []
    types = {"object": dict, "array": list, "string": str, "null": type(None),
             "boolean": bool, "number": (int, Decimal)}
    kind = rule.get("type")
    if kind and (not isinstance(value, types[kind]) or (kind == "number" and type(value) is bool)):
        return [f"{at}: expected {kind}"]
    if "const" in rule and (type(value) is not type(rule["const"]) or value != rule["const"]):
        return [f"{at}: expected {rule['const']!r}"]
    if "enum" in rule and value not in rule["enum"]:
        return [f"{at}: invalid option"]
    errors = []
    if kind == "string":
        if len(value) < rule.get("minLength", 0):
            errors.append(f"{at}: empty string")
        if "pattern" in rule and not re.fullmatch(rule["pattern"], value):
            errors.append(f"{at}: invalid format")
        try:
            if rule.get("format") == "date" and date.fromisoformat(value).isoformat() != value:
                raise ValueError()
            if rule.get("format") == "uri" and not urlsplit(value).scheme:
                raise ValueError()
        except ValueError:
            errors.append(f"{at}: invalid {rule['format']}")
    if kind == "number":
        for bound, invalid in (("minimum", lambda v, b: v < b),
                               ("maximum", lambda v, b: v > b),
                               ("exclusiveMinimum", lambda v, b: v <= b)):
            if bound in rule and invalid(value, rule[bound]):
                errors.append(f"{at}: outside {bound} {rule[bound]}")
    if kind == "array":
        for index, item in enumerate(value):
            errors.extend(schema_errors(item, rule["items"], f"{at}[{index}]"))
        if rule.get("uniqueItems") and not errors and len(value) != len(set(value)):
            errors.append(f"{at}: duplicate array entry")
    if kind == "object":
        props = rule.get("properties", {})
        for key in sorted(set(rule.get("required", [])) - value.keys()):
            errors.append(f"{at}.{key}: missing")
        for key, item in value.items():
            child = props.get(key, rule.get("additionalProperties", {}))
            if child is False:
                errors.append(f"{at}.{key}: unexpected property")
            else:
                errors.extend(schema_errors(item, child, f"{at}.{key}"))
    return errors


def unique_ids(rows, label, errors):
    ids = [row["id"] for row in rows]
    if len(set(ids)) != len(ids):
        errors.append(f"{label}: duplicate IDs")
    return set(ids)


def evidence_errors(source, program_id, intake, category):
    scope = dict(program_id=program_id, intake=intake, applicant_category=category)
    errors = []
    if source["scope"] != scope:
        errors.append(f"evidence {source['id']}: scope differs from record")
    if source["state"] in OFFICIAL | {"conflicting_official", "not_yet_announced"}:
        url = urlsplit(source["url"] or "")
        if url.scheme not in {"https", "http"} or not url.hostname or not source["support"] or not source["retrieved"]:
            errors.append(f"evidence {source['id']}: cited state requires URL, passage and retrieval date")
    return errors


def deadline_utc(row):
    if not all(row[key] for key in ("date", "time", "utc_offset")):
        return None
    offset = row["utc_offset"]
    if offset == "-00:00" or (offset[1:3] == "14" and offset[4:] != "00"):
        raise ValueError(f"deadline {row['id']}: invalid or unknown UTC offset")
    local = datetime.fromisoformat(f"{row['date']}T{row['time']}{offset}")
    return local.astimezone(timezone.utc)


def cyclic(rows):
    pending = {row["id"]: set(row["depends_on"]) for row in rows}
    while pending:
        ready = {key for key, dependencies in pending.items() if not dependencies}
        if not ready:
            return True
        pending = {key: dependencies - ready for key, dependencies in pending.items() if key not in ready}
    return False


def validate(kind, data):
    errors = schema_errors(data, read_json(SCHEMAS / f"{kind}.json"))
    if errors:
        return errors
    if kind == "program":
        ids = unique_ids(data["evidence"], "evidence", errors)
        for source in data["evidence"]:
            errors.extend(evidence_errors(source, data["id"], data["intake"], data["applicant_category"]))
        for field, claim in data["claims"].items():
            missing = set(claim["evidence_ids"]) - ids
            if missing:
                errors.append(f"claim {field}: unknown evidence IDs {sorted(missing)}")
            if claim["value"] is not None and not claim["evidence_ids"]:
                errors.append(f"claim {field}: non-null value requires evidence")
    if kind == "tracker":
        unique_ids(data["applications"], "applications", errors)
        for app in data["applications"]:
            if app["status"] in SUBMITTED and app["submission"] is None:
                errors.append(f"application {app['id']}: submission evidence or self-report required")
            rows = app["deadlines"]
            ids = unique_ids(rows, f"deadlines for {app['id']}", errors)
            closed = True
            for row in rows:
                if set(row["depends_on"]) - ids:
                    closed = False
                    errors.append(f"deadline {row['id']}: unknown dependency")
                if (row["timing"] == "fixed") != (row["date"] is not None):
                    errors.append(f"deadline {row['id']}: a date is required only for fixed timing")
                if (row["time"] and not row["date"]) or (row["utc_offset"] and not row["time"]):
                    errors.append(f"deadline {row['id']}: time requires a date and offset requires a time")
                try:
                    deadline_utc(row)
                except (ValueError, OverflowError) as error:
                    errors.append(str(error))
                if row["source"]:
                    errors.extend(evidence_errors(row["source"], app["program_id"], app["intake"],
                                                  row["applicant_category"]))
            if closed and cyclic(rows):
                errors.append(f"application {app['id']}: cyclic deadline dependencies")
    if kind == "comparison":
        criteria = unique_ids(data["criteria"], "criteria", errors)
        constraints = unique_ids(data["constraints"], "constraints", errors)
        unique_ids(data["candidates"], "candidates", errors)
        if not any(row["weight"] for row in data["criteria"]):
            errors.append("comparison: at least one positive weight required")
        for row in data["candidates"]:
            if set(row["checks"]) - constraints or set(row["scores"]) - criteria:
                errors.append(f"candidate {row['id']}: unknown criterion or constraint")
        for name, weights in data["scenarios"].items():
            if set(weights) != criteria or not any(weights.values()):
                errors.append(f"scenario {name}: provide all criteria and a positive total weight")
    if kind == "cost":
        unique_ids(data["items"], "cost items", errors)
        for row in data["items"]:
            if row["basis"] in {"one_time", "program"} and row["units"] != 1:
                errors.append(f"cost item {row['id']}: one-time and program costs require one unit")
            if row["kind"] == "confirmed_funding" and not row["source"]:
                errors.append(f"cost item {row['id']}: confirmed funding requires a source")
    return errors


def cost(data):
    totals = {"expense": Decimal(0), "confirmed_funding": Decimal(0)}
    missing, competitive = {key: [] for key in totals}, []
    for row in data["items"]:
        kind = row["kind"]
        if kind == "competitive_funding":
            competitive.append(row["id"])
            continue
        rate = data["rates"].get(row["currency"], {}).get("multiplier")
        multiplier = 1 if row["currency"] == data["currency"] else rate
        if None in (multiplier, row["units"], row["amount"]):
            missing[kind].append(row["id"])
        else:
            totals[kind] += Decimal(row["amount"]) * Decimal(row["units"]) * Decimal(multiplier)
    expenses, aid = totals["expense"], totals["confirmed_funding"]
    return {"currency": data["currency"], "horizon": data["horizon"],
            "gross_cost": None if missing["expense"] else str(expenses),
            "known_expenses": str(expenses), "known_confirmed_funding": str(aid),
            "net_cost": None if any(missing.values()) else str(expenses - aid),
            "missing": missing, "competitive_excluded": competitive,
            "assumptions": data["assumptions"], "rates": data["rates"]}


def weighted(rows, weights):
    active = {key: Decimal(value) for key, value in weights.items() if value > 0}
    ranked, missing = [], {}
    for row in rows:
        absent = [key for key in active if row["scores"].get(key) is None]
        if absent:
            missing[row["id"]] = absent
        else:
            numerator = sum(Decimal(row["scores"][key]) * weight for key, weight in active.items())
            ranked.append((row["id"], numerator / sum(active.values())))
    ranked.sort(key=lambda item: (-item[1], item[0]))
    return {"ranking": [{"id": key, "score": str(score)} for key, score in ranked],
            "missing_criteria": missing}


def compare(data):
    weights = {row["id"]: row["weight"] for row in data["criteria"]}
    eligible, failed, pending = [], {}, {}
    for row in data["candidates"]:
        checks = {item["id"]: row["checks"].get(item["id"]) for item in data["constraints"]}
        blockers = [key for key, value in checks.items() if value is False]
        unknown = [key for key, value in checks.items() if value is None]
        if blockers:
            failed[row["id"]] = {"failed": blockers, "unknown": unknown}
        elif unknown:
            pending[row["id"]] = unknown
        else:
            eligible.append(row)
    vectors = {row["id"]: tuple(row["scores"].get(key) for key in weights) for row in eligible}
    complete = {key: values for key, values in vectors.items() if None not in values}
    frontier = [key for key, values in complete.items() if not any(
        other != values and all(a >= b for a, b in zip(other, values)) for other in complete.values()
    )]
    return {"failed_constraints": failed, "pending_constraints": pending,
            "weighted": weighted(eligible, weights),
            "scenarios": {key: weighted(eligible, value) for key, value in data["scenarios"].items()},
            "lexicographic": sorted(complete, key=lambda key: (tuple(-v for v in complete[key]), key)),
            "pareto_among_complete": sorted(frontier), "partial_criteria": sorted(vectors.keys() - complete)}


def audit(data, as_of):
    findings = {}
    for source in data["evidence"]:
        due = source["recheck_on"] is not None and source["recheck_on"] <= as_of
        if due or source["state"] != "officially_verified":
            findings[source["id"]] = {"state": source["state"], "recheck_due": due}
    return findings


def fold_ics(line):
    parts, count, start = [], 0, 0
    for index, character in enumerate(line):
        width = len(character.encode("utf-8"))
        if count + width > 75:
            parts.append(line[start:index])
            start, count = index, 1
        count += width
    parts.append(line[start:])
    return "\r\n ".join(parts)


def calendar(data, stamp):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//GradAtlas//Deadlines//EN"]
    skipped = []
    for app in data["applications"]:
        for row in app["deadlines"]:
            if row["done"]:
                continue
            cutoff = deadline_utc(row)
            if cutoff is None or not row["source"] or row["source"]["state"] not in OFFICIAL:
                skipped.append(f"{app['id']}/{row['id']}")
                continue
            uid = uuid5(NAMESPACE_URL, json.dumps([data["applicant_id"], app["id"], row["id"]]))
            title = row["title"].replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")
            title = re.sub(r"\r\n|\r|\n", r"\\n", title)
            lines.extend(["BEGIN:VEVENT", f"UID:{uid}@gradatlas.invalid", "DTSTAMP:" + stamp,
                          "DTSTART:" + cutoff.strftime("%Y%m%dT%H%M%SZ"),
                          "SUMMARY:" + title, "END:VEVENT"])
    lines.append("END:VCALENDAR")
    return "\r\n".join(map(fold_ics, lines)) + "\r\n", skipped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    validation = commands.add_parser("validate")
    validation.add_argument("kind", choices=KINDS)
    validation.add_argument("input")
    for name in ("cost", "compare", "audit", "calendar"):
        child = commands.add_parser(name)
        child.add_argument("input")
        if name == "audit":
            child.add_argument("--as-of", required=True, type=date.fromisoformat)
        if name == "calendar":
            child.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    kinds = {"cost": "cost", "compare": "comparison", "audit": "program", "calendar": "tracker"}
    try:
        data = read_json(args.input)
        kind = args.kind if args.command == "validate" else kinds[args.command]
        errors = validate(kind, data)
        if errors:
            raise ValueError("\n".join(errors))
        if args.command == "validate":
            result = {"valid": True, "kind": kind}
        elif args.command == "cost":
            result = cost(data)
        elif args.command == "compare":
            result = compare(data)
        elif args.command == "audit":
            result = audit(data, args.as_of.isoformat())
        else:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            content, skipped = calendar(data, stamp)
            with args.output.open("xb") as handle:
                handle.write(content.encode("utf-8"))
            result = {"written": str(args.output), "skipped_uncertain": skipped}
        print(json.dumps(result, indent=2, ensure_ascii=True, default=str))
        return 0
    except (OSError, ArithmeticError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Find Java reuse signals and check path rules against a pinned diff."""
import argparse
from collections import defaultdict
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
QUERY_VALUE = re.compile(
    r'@QueryValue\s*\(\s*(?:value\s*=\s*)?"([A-Za-z][A-Za-z0-9_.-]*)"'
)
MATCH_LIMIT = 12


def git(repo, *args, allowed=(0,)):
    result = subprocess.run(
        ["git", "-C", repo, *args], capture_output=True, text=True,
        encoding="utf-8", errors="surrogateescape",
    )
    if result.returncode not in allowed:
        raise ValueError(result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout


def changed_java_paths(repo, base, head):
    raw = git(repo, "diff", "--no-ext-diff", "--name-status", "-z",
              "--diff-filter=AMRT", "--find-renames", base, head, "--")
    fields = iter(raw.rstrip("\0").split("\0") if raw else ())
    for status in fields:
        old_path = next(fields)
        path = next(fields) if status.startswith("R") else old_path
        if path.endswith(".java"):
            yield status, old_path, path


def added_lines(repo, base, head, old_path, path):
    patch = git(repo, "--literal-pathspecs", "diff", "--no-ext-diff",
                "--no-textconv", "--no-color", "--find-renames", "--unified=0",
                base, head, "--", *dict.fromkeys((old_path, path)))
    line_number = None
    for line in patch.split("\n"):
        if line.startswith("diff --git "):
            line_number = None
        match = HUNK.match(line)
        if match:
            line_number = int(match[1])
        elif line_number is not None and line.startswith(("+", " ")):
            if line.startswith("+"):
                yield line_number, line[1:]
            line_number += 1


def source_matches(repo, commit, term, mode, paths):
    word_flag = ("-w",) if mode == "word" else ()
    raw = git(repo, "grep", "--no-color", "--no-column", "-I", "-n", "-z", "-F",
              *word_flag, "-e", term, commit, "--", *paths, allowed=(0, 1))
    for line in raw.split("\n"):
        if line:
            location, number, _ = line.split("\0", 2)
            yield {"path": location.removeprefix(f"{commit}:"), "line": int(number)}


def read_probe_results(repo, base, head, file):
    if file is None:
        return []
    probes = json.loads(file.read_text(encoding="utf-8"))
    if not isinstance(probes, list):
        raise ValueError("probes must be a JSON array")
    results = []
    ids = set()
    for probe in probes:
        if not isinstance(probe, dict):
            raise ValueError("each probe must be a JSON object")
        probe_id, term, mode, paths = (
            probe.get(key) for key in ("id", "term", "mode", "paths")
        )
        if not isinstance(probe_id, str) or not probe_id.strip() or probe_id in ids:
            raise ValueError("each probe must have a unique nonempty id")
        if (
            not isinstance(term, str) or not term.strip()
            or term.splitlines() != [term] or "\0" in term
        ):
            raise ValueError(f"probe {probe_id} must have a nonempty single-line term")
        if mode not in ("word", "literal"):
            raise ValueError(f"probe {probe_id} mode must be word or literal")
        if not isinstance(paths, list) or not paths or any(
            not isinstance(path, str) or not path.strip() or path.startswith(":") or "\0" in path
            for path in paths
        ):
            raise ValueError(f"probe {probe_id} needs one or more repository path patterns")
        ids.add(probe_id)
        result = {"id": probe_id, "term": term, "mode": mode, "paths": paths}
        for side, commit in (("comparison", base), ("head", head)):
            matches = list(source_matches(repo, commit, term, mode, paths))
            result[side] = {"match_count": len(matches), "matches": matches[:MATCH_LIMIT]}
        results.append(result)
    return results


def load_rules(file):
    if file is None:
        return []
    raw = json.loads(file.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("path rules must be a JSON array")
    rules = []
    ids = set()
    for rule in raw:
        keys = ("id", "source", "scope", "require")
        if not isinstance(rule, dict) or any(
            not isinstance(rule.get(key), str) or not rule[key].strip()
            for key in keys
        ):
            raise ValueError("each path rule needs nonempty id, source, scope and require strings")
        if rule["id"] in ids:
            raise ValueError(f"duplicate path rule id {rule['id']}")
        ids.add(rule["id"])
        rules.append((rule["id"], rule["source"], re.compile(rule["scope"]),
                      re.compile(rule["require"])))
    return rules


def check(repo, base, head, rules):
    base_paths = git(repo, "ls-tree", "-r", "--name-only", "-z", base)
    filenames = defaultdict(list)
    for path in base_paths.split("\0"):
        if path.endswith(".java"):
            filenames[PurePosixPath(path).name].append(path)

    paths = []
    signals = []
    query_cache = {}
    for status, old_path, path in changed_java_paths(repo, base, head):
        paths.append(path)
        if status == "A":
            matches = filenames.get(PurePosixPath(path).name, [])
            if matches:
                signals.append({
                    "check": "same-java-filename", "path": path,
                    "matches": matches[:MATCH_LIMIT], "match_count": len(matches),
                })
        if status == "A" or status.startswith("R"):
            for rule_id, source, scope, require in rules:
                if scope.fullmatch(path) and not require.fullmatch(path):
                    signals.append({
                        "check": "configured-java-path", "path": path,
                        "rule": rule_id, "source": source,
                    })
        for number, line in added_lines(repo, base, head, old_path, path):
            for match in QUERY_VALUE.finditer(line):
                name = match[1]
                if name not in query_cache:
                    query_cache[name] = list(
                        source_matches(repo, base, f'"{name}"', "literal", ("*.java",))
                    )
                matches = [hit for hit in query_cache[name] if hit["path"] != old_path]
                if matches:
                    signals.append({
                        "check": "existing-query-parameter", "path": path,
                        "line": number, "name": name, "matches": matches[:MATCH_LIMIT],
                        "match_count": len(matches),
                    })
    return {
        "base": base, "head": head, "java_paths_examined": paths,
        "configured_rule_ids": [rule[0] for rule in rules],
        "signals": signals,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".")
    parser.add_argument("base", help="full comparison commit ID, usually the merge base")
    parser.add_argument("head", help="full review-head commit ID")
    parser.add_argument("--path-rules", type=Path, help="optional trusted JSON rules file")
    parser.add_argument("--probes", type=Path, help="optional JSON file of scoped source searches")
    args = parser.parse_args()
    if any(not COMMIT.fullmatch(commit) for commit in (args.base, args.head)):
        parser.error("base and head must be full lowercase commit IDs")
    try:
        for commit in (args.base, args.head):
            if git(args.repo, "cat-file", "-t", commit).strip() != "commit":
                raise ValueError(f"{commit} is not a commit")
        result = check(args.repo, args.base, args.head, load_rules(args.path_rules))
        result["probes"] = read_probe_results(args.repo, args.base, args.head, args.probes)
        print(json.dumps(result, indent=2, ensure_ascii=True))
    except (OSError, ValueError, re.error) as error:
        parser.exit(2, f"Repository check failed: {error}\n")


if __name__ == "__main__":
    main()

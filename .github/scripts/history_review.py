"""Read-only pre-release triage. Emit counts only, never matched data."""
import os
import re
import subprocess
from collections import Counter
from pathlib import PurePosixPath


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.PIPE)


RULES = {
    "credential": rb"-----BEGIN [^-]*PRIVATE KEY-----|(?:gh[pousr]_|github_pat_|sk-)[\w-]{18,}"
                  rb"|(?:AKIA|ASIA)[A-Z0-9]{16}|https?://[^/\s:@]+:[^/\s@]+@"
                  rb"|(?:token|password|secret|api[_-]?key)\s*[:=]\s*['\"][^\s'\"]{6,}",
    "personal": rb"(?:[a-z]:[\\/]users[\\/]|/(?:home|users)/[^\s/]+/)"
                rb"|\b[\w.+-]+@(?![\w.-]*noreply\.github\.com\b)[\w.-]+\.[a-z]{2,}",
}
GENERATED = {".exe", ".dll", ".so", ".zip", ".gz", ".whl", ".pyc", ".vvp", ".vcd"}


def review():
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise SystemExit("History review requires a full checkout")

    counts = Counter()
    blobs = set()
    paths = set()
    commits = git("rev-list", "--all").splitlines()
    for revision in commits:
        sha = revision.decode("ascii")
        author, committer, message = git("show", "-s", "--format=%ae%x00%ce%x00%B", sha).split(b"\0", 2)
        if any(not re.fullmatch(rb"(?:[^@]+@users\.noreply\.github\.com|noreply@github\.com)", address, re.I)
               for address in (author, committer)):
            counts["review author email"] += 1
        for key, pattern in RULES.items():
            if re.search(pattern, message, re.I):
                counts[key] += 1
        for entry in git("ls-tree", "-rz", sha).split(b"\0"):
            if not entry:
                continue
            meta, name = entry.split(b"\t", 1)
            mode, kind, oid = meta.split()
            if kind != b"blob" or mode == b"120000":
                counts["links or submodules"] += 1
                continue
            paths.add(name)
            if oid in blobs:
                continue
            blobs.add(oid)
            data = git("cat-file", "blob", oid)
            if b"\0" in data:
                counts["binary"] += 1
                continue
            for key, pattern in RULES.items():
                if re.search(pattern, data, re.I):
                    counts[key] += 1

    for name in paths:
        path = PurePosixPath(os.fsdecode(name).lower())
        if path.suffix in GENERATED or path.name in {".env", "id_rsa", "id_ed25519"}:
            counts["sensitive filenames"] += 1

    summary = f"{len(commits)} commits, {len(blobs)} blobs, {len(paths)} paths"
    summary += ", " + (", ".join(f"{v} {k}" for k, v in sorted(counts.items())) or "no pattern hits")
    print(summary)
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"summary={summary}", file=output)


if __name__ == "__main__":
    review()

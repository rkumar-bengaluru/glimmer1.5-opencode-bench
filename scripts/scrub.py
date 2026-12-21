"""Make a run folder safe to commit: Harbor writes the agent's environment, the API key included, into its files.

    python3 scripts/scrub.py runs/<run> [more dirs...]

Replaces every value in .env, OPENROUTER_KEY from the environment, and your git email with <redacted>, including
Harbor's partly masked copies ("sk-o****xyz"), and your home folder in the paths Harbor records with "~". Deletes opencode's session database (trajectory.json and opencode's
log are kept). Prints counts only, never values. Exits 1 if any secret value is still present.
"""
import os, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def secrets() -> dict[str, str]:
    vals = {}
    env = ROOT / ".env"
    for line in env.read_text().splitlines() if env.exists() else []:
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = (s.strip() for s in line.split("=", 1))
            if len(v := v.strip("\"'")) >= 6:
                vals[k] = v
    if os.environ.get("OPENROUTER_KEY"):
        vals.setdefault("OPENROUTER_KEY", os.environ["OPENROUTER_KEY"])
    email = subprocess.run(["git", "config", "user.email"], capture_output=True, text=True).stdout.strip()
    if email:
        vals["GIT_EMAIL"] = email
    return vals


def scrub(root: pathlib.Path, vals: dict[str, str]) -> tuple[int, int]:
    removed = 0
    for p in list(root.rglob("opencode.db*")):
        shutil.rmtree(p) if p.is_dir() else p.unlink()
        removed += 1
    names = "|".join(map(re.escape, vals)) or "(?!)"
    changed = 0
    for p in (p for p in root.rglob("*") if p.is_file()):
        try:
            t = p.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        n = t
        for v in sorted(vals.values(), key=len, reverse=True):
            n = n.replace(v, "<redacted>")
        n = re.sub(rf'("(?:{names})"\s*:\s*)"[^"]*"', r'\1"<redacted>"', n)
        n = n.replace(str(pathlib.Path.home()), "~")
        if n != t:
            p.write_text(n)
            changed += 1
    return changed, removed


if __name__ == "__main__":
    vals, bad = secrets(), 0
    if not any(k != "GIT_EMAIL" for k in vals):
        sys.exit("no OPENROUTER_KEY in .env or the environment: nothing to scrub against")
    for d in map(pathlib.Path, sys.argv[1:]):
        changed, removed = scrub(d, vals)
        left = sum(1 for p in d.rglob("*") if p.is_file() for v in vals.values() if v.encode() in p.read_bytes())
        bad += left
        print(f"{d}: {changed} files scrubbed, {removed} session files removed, {left} secret values left")
    sys.exit(1 if bad else 0)

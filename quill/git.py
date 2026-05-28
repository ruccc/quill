import subprocess
from pathlib import Path


def _run_git(notes_dir: Path, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git"] + args,
        cwd=str(notes_dir),
        capture_output=True,
        text=True,
        timeout=30,
    )


def git_init(notes_dir: Path) -> bool:
    notes_dir = notes_dir.expanduser().resolve()
    notes_dir.mkdir(parents=True, exist_ok=True)
    result = _run_git(notes_dir, ["init"])
    if result.returncode != 0:
        return False
    gitignore = notes_dir / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text(".trash/\n")
    _run_git(notes_dir, ["add", "."])
    _run_git(notes_dir, ["commit", "-m", "Initialized quill notes"])
    return True


def git_commit(notes_dir: Path, message: str) -> bool:
    notes_dir = notes_dir.expanduser().resolve()
    _run_git(notes_dir, ["add", "-A"])
    result = _run_git(notes_dir, ["commit", "-m", message])
    return result.returncode == 0


def git_log(notes_dir: Path, oneline: bool = False, n: int = 10) -> str:
    notes_dir = notes_dir.expanduser().resolve()
    args = ["log"]
    if oneline:
        args.append("--oneline")
    args.extend(["-n", str(n)])
    result = _run_git(notes_dir, args)
    return result.stdout


def has_uncommitted_changes(notes_dir: Path) -> bool:
    notes_dir = notes_dir.expanduser().resolve()
    if not (notes_dir / ".git").exists():
        return False
    result = _run_git(notes_dir, ["status", "--porcelain"])
    return len(result.stdout.strip()) > 0

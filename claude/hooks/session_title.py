#!/usr/bin/env python3
"""Keep Claude Code session names meaningful and synced with Remote Control.

Claude Code hooks call this script. When a hook returns ``sessionTitle``,
Claude Code renames the session, and Remote Control follows that name.

Naming rules, in order:
    1. The session has a PR -> ``<number>-<slug>``, e.g. ``254-reward-fix``.
       A name you set yourself is kept and only gets the number added in front.
    2. You set a name -> it is left alone.
    3. Otherwise -> the AI-generated title, or the first words of your first prompt.

Empty names and machine defaults such as ``my-laptop-local-curried-rabin``
never count as names you set.

PR lookups run in a detached background process, so prompts never wait on the
network. A PR found this way shows up in the name on the next prompt.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

CONFIG_DIR = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
STATE_DIR = CONFIG_DIR / "session-title"
LOG_FILE = STATE_DIR / "refresh.log"
# Re-check a branch with no PR this often; a found PR is re-checked hourly.
NO_PR_TTL_S = 90
PR_TTL_S = 3600
PR_URL_RE = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/pull/(\d+)")
AI_TITLE_RE = re.compile(r'"type":"ai-title","aiTitle":("(?:[^"\\]|\\.)*")')
# Branch names that say nothing about the work (remote/agent worktrees, defaults).
JUNK_BRANCH_RE = re.compile(r"^(main|master|develop|HEAD)$|^bridge-cse|^worktree-|[A-Za-z0-9]{16,}")
# The body of a message from another session, after its header paragraph.
CROSS_SESSION_RE = re.compile(r"<cross-session-message[^>]*>.*?\n\s*\n(.*?)(?:</cross-session-message>|$)", re.DOTALL)
# The greeting such a message opens with says nothing about the work.
CLOUD_GREETING_RE = re.compile(r'^(hi|hello),? this is the cloud session( "[^"]*")?( \([^)]*\))?[\s.,:;-]*', re.IGNORECASE)
SLUG_WORDS = 4
PROMPT_TITLE_WORDS = 6
TITLE_MAX_CHARS = 50
# These starts can open a new Remote Control session, so the name is always re-sent.
RESEND_SOURCES = {"startup", "resume", "fork"}


def _read_json(path: Path) -> Dict[str, Any]:
    """Return the JSON object stored at ``path``, or ``{}`` if the file is absent."""
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def _write_json(path: Path, data: Dict[str, Any]) -> None:
    """Write ``data`` atomically so concurrent sessions never see a partial file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data))
    tmp.replace(path)


def _session_file(session_id: str, kind: str = "state") -> Path:
    """Return a session's ``state`` file (hook-owned) or ``pr`` file (background-owned)."""
    return STATE_DIR / "sessions" / f"{session_id}.{kind}.json"


def _git(cwd: str, *args: str) -> Optional[str]:
    """Run a git command in ``cwd``; return stripped stdout, or None outside a repo."""
    proc = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)
    return proc.stdout.strip() if proc.returncode == 0 else None


def _branch_key(cwd: str) -> Optional[Dict[str, str]]:
    """Return the repo root, branch and cache file for ``cwd``, or None if not on a branch."""
    root = _git(cwd, "rev-parse", "--show-toplevel")
    branch = _git(cwd, "branch", "--show-current") if root else None
    if not root or not branch:
        return None
    digest = hashlib.sha1(f"{root}\0{branch}".encode()).hexdigest()[:16]
    return {"root": root, "branch": branch, "file": str(STATE_DIR / "branches" / f"{digest}.json")}


def _spawn(*args: str) -> None:
    """Run this script with ``args`` in a detached process, logging errors to LOG_FILE."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a") as log:
        subprocess.Popen(
            [sys.executable, __file__, *args],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=log,
            start_new_session=True,
        )


def _gh_pr(target: Optional[str], cwd: str) -> Optional[Dict[str, Any]]:
    """Look up a PR with ``gh pr view``; return None only if gh reports no PR."""
    cmd = ["gh", "pr", "view", *([target] if target else []), "--json", "number,title,url,state,headRefName"]
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=30)
    if proc.returncode != 0:
        if "no pull requests found" in proc.stderr:
            return None
        raise RuntimeError(f"{' '.join(cmd)} failed in {cwd}: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def refresh_branch(cwd: str) -> None:
    """Background job: store the PR (or its absence) for the branch checked out in ``cwd``.

    Args:
        cwd: Directory inside a git work tree.

    Example:
        >>> refresh_branch("/Users/masya/Developer/chairon-kg")  # writes branches/<hash>.json
    """
    key = _branch_key(cwd)
    if key is None:
        return
    pr = _gh_pr(None, key["root"])
    _write_json(Path(key["file"]), {"branch": key["branch"], "pr": pr, "checked_at": time.time()})


def bind_pr(session_id: str, url: str, cwd: str) -> None:
    """Background job: link the PR at ``url`` to a session, so it wins over branch lookup.

    Args:
        session_id: Claude Code session id.
        url: GitHub PR URL printed by ``gh pr create``.
        cwd: Directory to run gh in.

    Example:
        >>> bind_pr("6e31...", "https://github.com/o/r/pull/254", "/tmp")
    """
    _write_json(_session_file(session_id, "pr"), {"pr": _gh_pr(url, cwd)})


def scan_transcript(session_id: str, transcript_path: str, cwd: str) -> None:
    """Background job: link the last PR this session created with ``gh pr create``.

    Covers sessions started before this hook existed, and PRs pushed under a
    branch name that differs from the local one.

    Args:
        session_id: Claude Code session id.
        transcript_path: The session's JSONL transcript.
        cwd: Directory to run gh in.

    Example:
        >>> scan_transcript("6e31...", "~/.claude-chairon/projects/x/6e31....jsonl", "/tmp")
    """
    create_ids = set()
    url = None
    with open(transcript_path) as f:
        for line in f:
            if "gh pr create" not in line and "/pull/" not in line:
                continue
            content = (json.loads(line).get("message") or {}).get("content")
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_use" and "gh pr create" in json.dumps(block.get("input")):
                    create_ids.add(block["id"])
                elif block.get("type") == "tool_result" and block.get("tool_use_id") in create_ids:
                    match = PR_URL_RE.search(json.dumps(block.get("content")))
                    url = match.group(0) if match else url
    if url:
        bind_pr(session_id, url, cwd)


def _cached_branch_pr(cwd: str) -> Optional[Dict[str, Any]]:
    """Return the cached PR for ``cwd``'s branch; start a background refresh if stale."""
    key = _branch_key(cwd)
    if key is None:
        return None
    entry = _read_json(Path(key["file"]))
    ttl = PR_TTL_S if entry.get("pr") else NO_PR_TTL_S
    if time.time() - entry.get("checked_at", 0) > ttl:
        _spawn("--refresh", cwd)
    return entry.get("pr")


def _shorten(title: str) -> str:
    """Cut ``title`` at a word boundary so it fits in TITLE_MAX_CHARS."""
    if len(title) <= TITLE_MAX_CHARS:
        return title
    return title[:TITLE_MAX_CHARS].rsplit(" ", 1)[0]


def _latest_ai_title(transcript_path: str) -> Optional[str]:
    """Return the last AI-generated title in the transcript (read from its tail)."""
    path = Path(transcript_path)
    if not path.is_file():
        return None
    with path.open("rb") as f:
        f.seek(max(0, path.stat().st_size - 2_000_000))
        titles = AI_TITLE_RE.findall(f.read().decode("utf-8", errors="ignore"))
    if not titles:
        return None
    # Keep the part before a "⑂" side-note.
    return _shorten(json.loads(titles[-1]).split("⑂")[0].strip())


def prompt_title(prompt: str) -> Optional[str]:
    """Turn a user prompt into a short name, or None if it has no plain words.

    Args:
        prompt: Text the user typed.

    Returns:
        The prompt's first words, or None for slash commands and injected tags.
        A message from another session is named after its body.

    Example:
        >>> prompt_title("Fix the flaky login test in CI please, it keeps failing")
        'Fix the flaky login test in'
    """
    cross_session = CROSS_SESSION_RE.search(prompt)
    text = CLOUD_GREETING_RE.sub("", cross_session.group(1).strip()) if cross_session else prompt.strip()
    if not text or text[0] in "/<":
        return None
    return _shorten(" ".join(text.split()[:PROMPT_TITLE_WORDS]))


def _transcript_first_prompt(transcript_path: str) -> Optional[str]:
    """Return a title from the transcript's first plain user prompt, for resumed sessions."""
    path = Path(transcript_path)
    if not path.is_file():
        return None
    with path.open() as f:
        for line in f:
            if '"type":"user"' not in line:
                continue
            entry = json.loads(line)
            content = (entry.get("message") or {}).get("content")
            if entry.get("type") != "user" or not isinstance(content, str):
                continue
            # Other meta entries are injected text, but cross-session messages are real requests.
            if entry.get("isMeta") and not CROSS_SESSION_RE.search(content):
                continue
            title = prompt_title(content)
            if title:
                return title
    return None


def is_default_name(name: Optional[str], cwd: str) -> bool:
    """Tell whether ``name`` is empty or a machine-made default, not a real name.

    Args:
        name: The session's name right now.
        cwd: The session's directory; Claude Code derives names like ``masya-82`` from it.

    Returns:
        True for an empty name, ``<host>[-local]-<word>-<word>[-N]`` or ``<folder>[-N]``.

    Example:
        >>> is_default_name("reward-fix", "/tmp/proj")
        False
    """
    if not name:
        return True
    host = re.escape(socket.gethostname().split(".")[0].lower())
    folder = re.escape(Path(cwd).name.lower())
    return bool(re.fullmatch(rf"{host}(-local)?-[a-z]+-[a-z]+(-\d{{1,4}})?|{folder}(-\d+)?", name.lower()))


def _slugify(text: str, words: int) -> str:
    """Lowercase ``text`` and join its first ``words`` alphanumeric words with hyphens."""
    return "-".join(re.findall(r"[a-z0-9]+", text.lower())[:words])


def _pr_slug(pr: Dict[str, Any]) -> str:
    """Describe a PR in a few words: its head branch if meaningful, else its title."""
    number = str(pr["number"])
    leaf = pr["headRefName"].split("/")[-1]
    if leaf and not JUNK_BRANCH_RE.search(leaf):
        # Drop a number the branch already carries, e.g. "pr-229-integrate-test".
        return re.sub(rf"^(pr-?)?{number}-", "", leaf.lower())
    # Strip a conventional-commit prefix like "feat(score): " and any "(...)" notes.
    title = re.sub(r"^\w+(\([^)]*\))?!?:\s*", "", pr["title"])
    return _slugify(re.sub(r"\([^)]*\)", "", title), SLUG_WORDS)


def desired_title(
    current: Optional[str],
    user_named: bool,
    pr: Optional[Dict[str, Any]],
    fallback: Optional[str],
) -> Optional[str]:
    """Pick the session name from the current name, the PR and a fallback title.

    Args:
        current: The session's name right now.
        user_named: True if the user chose ``current``.
        pr: PR dict from gh (``number``, ``title``, ``headRefName``), or None.
        fallback: AI title or first-prompt title, or None if neither exists yet.

    Returns:
        The name to apply, or None to leave the session as it is.

    Example:
        >>> desired_title("reward-fix", True, {"number": 254, "title": "x", "headRefName": "b"}, None)
        '254-reward-fix'
        >>> desired_title(None, False, None, "Laptop slowness diagnosis")
        'Laptop slowness diagnosis'
    """
    if pr and user_named:
        if re.match(r"^\d+\b", current):
            return None
        sep = " " if " " in current else "-"
        return f"{pr['number']}{sep}{current}"
    if pr:
        return f"{pr['number']}-{_pr_slug(pr)}"
    if user_named:
        return None
    return fallback


def handle_title_event(payload: Dict[str, Any]) -> None:
    """Print a ``sessionTitle`` hook response when the session name should change."""
    if payload.get("agent_type"):
        return
    session_id = payload["session_id"]
    cwd = payload.get("cwd") or os.getcwd()
    transcript = payload.get("transcript_path", "")
    state = _read_json(_session_file(session_id))
    if not state.get("scanned") and os.path.isfile(transcript):
        state["scanned"] = True
        _spawn("--scan", session_id, transcript, cwd)
    if not state.get("prompt_title"):
        state["prompt_title"] = prompt_title(payload.get("prompt", "")) or _transcript_first_prompt(transcript)

    pr = _read_json(_session_file(session_id, "pr")).get("pr") or _cached_branch_pr(cwd)
    current = payload.get("session_title") or None
    user_named = not is_default_name(current, cwd) and current != state.get("auto_title")
    fallback = _latest_ai_title(transcript) or state["prompt_title"]
    event = payload["hook_event_name"]
    resend = event == "SessionStart" and payload.get("source") in RESEND_SOURCES
    title = desired_title(current, user_named, pr, fallback) or (current if resend and user_named else None)
    if title and title != current:
        # A prefixed user name stays the user's, so later runs won't replace it.
        state["auto_title"] = None if user_named else title
    if title and (title != current or resend):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "sessionTitle": title}}))
    _write_json(_session_file(session_id), state)


def handle_post_tool(payload: Dict[str, Any]) -> None:
    """After a Bash ``gh pr create``, link the printed PR URL to the session."""
    command = payload.get("tool_input", {}).get("command", "")
    if not re.search(r"\bgh\s+pr\s+create\b", command):
        return
    match = PR_URL_RE.search(json.dumps(payload.get("tool_response", "")))
    if match:
        _spawn("--bind", payload["session_id"], match.group(0), payload.get("cwd") or os.getcwd())


def main() -> None:
    """Dispatch a background job (``--refresh``/``--bind``/``--scan``) or a hook event from stdin."""
    jobs = {"--refresh": refresh_branch, "--bind": bind_pr, "--scan": scan_transcript}
    if sys.argv[1:2] and sys.argv[1] in jobs:
        jobs[sys.argv[1]](*sys.argv[2:])
        return
    payload = json.load(sys.stdin)
    if payload["hook_event_name"] == "PostToolUse":
        handle_post_tool(payload)
    else:
        handle_title_event(payload)


if __name__ == "__main__":
    main()

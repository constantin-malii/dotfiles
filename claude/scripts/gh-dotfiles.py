#!/usr/bin/env python3
"""Run `gh` against constantin-malii/dotfiles as the PERSONAL account.

Why this exists
---------------
This machine's `gh` is authenticated as the WORK account `constantinmalii`, which has
read-only access to `constantin-malii/dotfiles` (`push: false`). Opening a pull request
from a same-repo branch needs write, so plain `gh pr create` fails here. Pushing is
unaffected: that goes over SSH (`github-work` -> `id_work`), which does have write.

So the token this wrapper uses needs only:

    Metadata       Read-only   (mandatory)
    Contents       Read-only   (read the branch and base)
    Pull requests  Read+write  (open the PR)

Deliberately NOT Contents write: this wrapper cannot push, delete branches or tags, or
merge anything. Keep it that way -- widening the token widens every call below.

The token lives OUTSIDE the repository, in a file of its own so its expiry and
revocation are independent of any other token on this machine.

Design is ported from `tools/gh_clsk.py` in the clsk repos (decision D-037), reduced to
what dotfiles needs. The four properties worth keeping:

  1. The token is read from a file, never from a flag, an env var or the repo.
  2. The child environment is scrubbed of every GH_*/GITHUB_* variable, which removes
     the work credentials and anything that redirects gh (host, config dir, enterprise
     token, debug output) in one rule -- rather than trying to name them.
  3. The login is verified before every call, so a wrong or rotated token fails loudly
     instead of acting as the wrong account.
  4. An allow-list of subcommands, and `--repo` refused, so the pinned repository cannot
     be steered somewhere else by an argument.

Never print the token. Errors name the PROPERTY, never the value.

Usage
-----
    python gh-dotfiles.py --check
    python gh-dotfiles.py pr create --title "..." --body-file path --base main --head branch
    python gh-dotfiles.py pr list --state open
    python gh-dotfiles.py --self-test
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Mapping, Sequence

REPO = "constantin-malii/dotfiles"
LOGIN = "constantin-malii"

TOKEN_FILE_ENV = "DOTFILES_GH_TOKEN_FILE"  # noqa: S105 - variable name, not a token
TOKEN_PROPERTY = "api_token"  # noqa: S105 - property name, not a token
DEFAULT_TOKEN_FILE = Path.home() / ".github-personal" / ".credentials-dotfiles"

# Read operations plus PR creation and description edits. No merge, no close: this wrapper's
# token cannot merge anyway, and a short list is easier to reason about than a long one. Add to
# this only with a reason.
#
# `pr edit` is here because a PR description goes stale as review changes the branch under it,
# and a stale description is read as the truth by whoever reviews next. It stays confined: the
# repository is pinned, `--repo` is refused, and the token is Pull requests WRITE with no
# Contents write, so it cannot merge, push or delete a branch.
ALLOWED: tuple[tuple[str, ...], ...] = (
    ("pr", "create"),
    ("pr", "edit"),
    ("pr", "view"),
    ("pr", "list"),
    ("pr", "status"),
    ("pr", "diff"),
    ("repo", "view"),
)

# `--repo` would defeat the pinned repository. The others are destructive and the token
# cannot perform them, but refusing early gives a clear message instead of a 403.
#
# Compared by FLAG NAME, not by whole argument: gh accepts `--repo=owner/name`, so a
# membership test against the raw args (`"--repo" in args`) refuses `--repo x/y` and waves
# `--repo=x/y` straight through. Short flags take an attached value too (`-Rowner/name`),
# which is why those are matched by prefix.
REFUSED_FLAGS = ("--repo", "--delete-branch", "--admin", "--auto")
REFUSED_SHORT_PREFIXES = ("-R",)

ROOT = Path(__file__).resolve().parent


class Refused(Exception):
    """A refusal that is this wrapper's own, not GitHub's."""


def parse_credentials(text: str, prop: str) -> str:
    """Value of `prop` from a `key=value` / `key: value` file. Never echoes a value."""
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        for sep in ("=", ":"):
            if sep in line:
                key, value = line.split(sep, 1)
                if key.strip() == prop:
                    value = value.strip().strip("\"'")
                    if not value:
                        raise Refused(f"property {prop!r} is present but empty")
                    return value
                break
    raise Refused(f"no {prop!r} property found")


def token_file(environ: Mapping[str, str]) -> Path:
    path = Path(environ.get(TOKEN_FILE_ENV) or DEFAULT_TOKEN_FILE).expanduser().resolve()
    if path == ROOT or ROOT in path.parents:
        raise Refused(f"the token file must live outside the repository, not at {path}")
    if not path.is_file():
        raise Refused(
            f"no token file at {path}. Create a fine-grained token as {LOGIN} "
            f"(Metadata read, Contents read, Pull requests write; repository {REPO}) "
            f"and save it as `{TOKEN_PROPERTY}=<value>` there, or set {TOKEN_FILE_ENV}"
        )
    return path


def read_token(path: Path) -> str:
    try:
        return parse_credentials(path.read_text(encoding="utf-8"), TOKEN_PROPERTY)
    except Refused as exc:
        raise Refused(f"{path}: {exc}") from None


def child_environment(environ: Mapping[str, str], token: str) -> dict[str, str]:
    """Copy of `environ` with every GH_*/GITHUB_* setting removed, repository pinned.

    Dropping the whole prefix (rather than naming GH_TOKEN, GH_HOST, GH_CONFIG_DIR,
    GITHUB_TOKEN ...) means a variable invented by a future gh release cannot silently
    redirect this call or reinstate the work credentials.
    """
    env = {
        k: v
        for k, v in environ.items()
        if not k.upper().startswith(("GH_", "GITHUB_"))
    }
    env.update({"GH_TOKEN": token, "GH_REPO": REPO, "GH_PROMPT_DISABLED": "1"})
    return env


def check_arguments(args: Sequence[str]) -> None:
    if not args:
        raise Refused("no gh arguments given")
    for arg in args:
        name = arg.split("=", 1)[0]          # `--repo=x/y` carries its value in the token
        if name in REFUSED_FLAGS:
            raise Refused(f"{name} is refused: the repository is pinned to {REPO}")
        for short in REFUSED_SHORT_PREFIXES:
            if arg.startswith(short):        # `-R x/y` and `-Rx/y` alike
                raise Refused(f"{short} is refused: the repository is pinned to {REPO}")
    for allowed in ALLOWED:
        if tuple(args[: len(allowed)]) == allowed:
            return
    shown = ", ".join(" ".join(a) for a in ALLOWED)
    raise Refused(f"{' '.join(args[:2])!r} is not allowed. Allowed: {shown}")


def run_gh(args: Sequence[str], env: Mapping[str, str]) -> tuple[int, str, str]:
    try:
        result = subprocess.run(
            ["gh", *args], check=False, env=dict(env), capture_output=True, text=True
        )
    except FileNotFoundError:
        raise Refused("gh is not on PATH") from None
    return result.returncode, result.stdout, result.stderr


def verify_login(env: Mapping[str, str]) -> None:
    code, out, _ = run_gh(["api", "user", "--jq", ".login"], env)
    if code != 0:
        raise Refused("the token was rejected by GitHub (expired, revoked or mistyped?)")
    if out.strip() != LOGIN:
        raise Refused(f"the token authenticates as {out.strip()!r}, not {LOGIN!r}")


def self_test() -> int:
    """Exercise everything that does not need the network or the real token."""
    failures: list[str] = []

    def check(name: str, condition: bool) -> None:
        if not condition:
            failures.append(name)

    env = child_environment(
        {"GH_TOKEN": "work-token", "GITHUB_TOKEN": "x", "GH_HOST": "h", "PATH": "/bin"},
        "fake",
    )
    check("work GH_TOKEN replaced", env["GH_TOKEN"] == "fake")
    check("GITHUB_TOKEN dropped", "GITHUB_TOKEN" not in env)
    check("GH_HOST dropped", "GH_HOST" not in env)
    check("repo pinned", env["GH_REPO"] == REPO)
    check("unrelated vars kept", env["PATH"] == "/bin")

    check("api_token parsed (=)", parse_credentials("api_token=abc\n", "api_token") == "abc")
    check("api_token parsed (:)", parse_credentials("api_token: abc\n", "api_token") == "abc")
    check("comments ignored", parse_credentials("# api_token=no\napi_token=yes\n", "api_token") == "yes")
    for text, label in (("", "empty file"), ("other=1\n", "wrong property"), ("api_token=\n", "empty value")):
        try:
            parse_credentials(text, "api_token")
            failures.append(f"{label} should refuse")
        except Refused as exc:
            check(f"{label} names no value", "abc" not in str(exc))

    for args in (["pr", "create"], ["pr", "list"], ["pr", "view", "76"],
                 ["pr", "edit", "78", "--body-file", "x.md"]):
        try:
            check_arguments(args)
        except Refused:
            failures.append(f"{args} should be allowed")
    for args in (
        ["pr", "merge"],
        ["repo", "delete"],
        ["api", "user"],                      # `gh api` is no longer reachable at all
        ["pr", "create", "--repo", "x/y"],
        ["pr", "create", "--repo=x/y"],       # value attached by `=`
        ["pr", "create", "-R", "x/y"],
        ["pr", "create", "-Rx/y"],            # short flag with attached value
        ["pr", "create", "--delete-branch"],
        ["pr", "edit", "78", "--repo", "x/y"],   # the pin holds for edits too
        ["pr", "edit", "78", "-Rx/y"],
        ["pr", "close", "78"],                   # widening to edit must not widen to close
        [],
    ):
        try:
            check_arguments(args)
            failures.append(f"{args} should be refused")
        except Refused:
            pass

    for name in failures:
        print(f"FAIL {name}")
    print(f"self-test: {'FAILED' if failures else 'ok'} ({len(failures)} failures)")
    return 1 if failures else 0


def main(argv: Sequence[str]) -> int:
    args = list(argv[1:])
    if args == ["--self-test"]:
        return self_test()
    # `--check` has its own path rather than being spelled as `api user`: `gh api` takes
    # -X/--method, --input and --field, so allow-listing `api user` for the sake of this
    # one call would hand every caller an arbitrary-request primitive against the API.
    check_only = args == ["--check"]
    try:
        if not check_only:
            check_arguments(args)
        env = child_environment(os.environ, read_token(token_file(os.environ)))
        verify_login(env)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    if check_only:
        print(f"ok: authenticated as {LOGIN} for {REPO}")
        return 0
    code, out, err = run_gh(args, env)
    if out:
        sys.stdout.write(out)
    if err:
        sys.stderr.write(err)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))

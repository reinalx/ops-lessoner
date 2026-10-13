#!/usr/bin/env python3
"""PreToolUse hook: only a human merges into `main`, so Claude cannot merge PRs or push to it."""
import json
import os
import re
import shlex
import subprocess
import sys

TRUNK = "main"
SHELLS = ("bash", "sh", "zsh")
COMMAND_PREFIXES = ("sudo", "env", "command", "exec", "nohup", "time")
SUBSTITUTIONS = re.compile(r"\$\(([^()]*)\)|`([^`]*)`")
GIT_OPTIONS_WITH_VALUE = ("-C", "-c")


def block(reason: str) -> None:
    print(f"Bloqueado por guard-trunk: {reason}. Los cambios llegan a `{TRUNK}` solo por PR "
          "aprobada y mergeada por un humano (ver CLAUDE.md).", file=sys.stderr)
    sys.exit(2)


def current_branch(directory: str) -> str:
    try:
        return subprocess.run(["git", "-C", directory, "branch", "--show-current"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def targets_trunk(refspec: str) -> bool:
    destination = refspec.lstrip("+").split(":")[-1]
    return destination in (TRUNK, f"refs/heads/{TRUNK}")


def check_push(args: list[str], directory: str) -> None:
    if "--all" in args or "--mirror" in args:
        block("`git push --all/--mirror` también empuja `main`")
    _remote, *refspecs = [arg for arg in args if not arg.startswith("-")] or [""]
    if any(targets_trunk(refspec) for refspec in refspecs):
        block("`git push` hacia `main`")
    if not refspecs and current_branch(directory) == TRUNK:
        block("`git push` estando en `main`")


def without_git_global_options(args: list[str], directory: str) -> tuple[list[str], str]:
    while args and args[0].startswith("-"):
        if args[0] == "-C" and len(args) > 1:
            directory = os.path.join(directory, os.path.expanduser(args[1]))
        args = args[2:] if args[0] in GIT_OPTIONS_WITH_VALUE else args[1:]
    return args, directory


def check_git(args: list[str], directory: str) -> None:
    args, directory = without_git_global_options(args, directory)
    subcommand, *rest = args or [""]
    if subcommand == "merge":
        block("`git merge` (usa `git rebase origin/main` para actualizar la rama)")
    if subcommand == "push":
        check_push(rest, directory)


def check_gh(args: list[str]) -> None:
    if args[:2] == ["pr", "merge"]:
        block("`gh pr merge`")
    if args[:1] == ["api"] and any(re.search(r"/merges?\b", arg) for arg in args):
        block("merge mediante la API de GitHub")


def check_segment(tokens: list[str], directory: str) -> str:
    """Returns the working directory for the next command, so `cd <repo> && git push` is checked in <repo>."""
    while tokens and ("=" in tokens[0] or os.path.basename(tokens[0]) in COMMAND_PREFIXES):
        tokens = tokens[1:]
    if not tokens:
        return directory
    program, args = os.path.basename(tokens[0]), tokens[1:]
    if program == "cd":
        return os.path.join(directory, os.path.expanduser(args[0] if args else "~"))
    if program in SHELLS and "-c" in args[:-1]:
        check_command(args[args.index("-c") + 1], directory)
    elif program == "git":
        check_git(args, directory)
    elif program == "gh":
        check_gh(args)
    return directory


def shell_tokens(command: str) -> list[str]:
    lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        return list(lexer)
    except ValueError:  # unbalanced quotes
        return [token.strip("\"'") for token in re.split(r"\s+|(&&|\|\||;|\|)", command) if token]


def is_operator(token: str) -> bool:
    return all(char in "();<>|&" for char in token)


def check_command(command: str, directory: str) -> None:
    for substitution in SUBSTITUTIONS.finditer(command):
        check_command(substitution.group(1) or substitution.group(2) or "", directory)
    segment: list[str] = []
    for token in [*shell_tokens(command), ";"]:
        if is_operator(token):
            directory = check_segment(segment, directory)
            segment = []
        else:
            segment.append(token)


def main() -> None:
    payload = json.load(sys.stdin)
    check_command(payload.get("tool_input", {}).get("command", ""), payload.get("cwd") or os.getcwd())


if __name__ == "__main__":
    main()

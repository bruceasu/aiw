"""Operations on ordinary linked Git worktrees in the invoking repository."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass, replace
from pathlib import Path


class WorktreeError(Exception):
    pass


@dataclass(frozen=True)
class Worktree:
    path: Path
    branch: str
    head: str
    locked: bool


def git(path: Path, *args: str, allowed=(0,), data: bytes | None = None) -> subprocess.CompletedProcess:
    result = subprocess.run(["git", *args], cwd=path, input=data, capture_output=True)
    if result.returncode not in allowed:
        detail = (result.stderr or result.stdout).decode("utf-8", "replace").strip()
        raise WorktreeError(detail or f"git {args[0]} failed in {path} ({result.returncode})")
    return result


def output(path: Path, *args: str) -> str:
    return git(path, *args).stdout.decode("utf-8", "surrogateescape").rstrip("\r\n")


def worktrees() -> list[Worktree]:
    # An inherited index or repository override could direct a command to a
    # different checkout even when its working directory is correct.
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"):
        if name in os.environ:
            raise WorktreeError(f"unset {name} before operating on another worktree")
    listing = output(Path.cwd(), "worktree", "list", "--porcelain", "-z")
    trees = []
    for record in listing.rstrip("\0").split("\0\0"):
        fields = {}
        for item in record.split("\0"):
            key, _, value = item.partition(" ")
            fields[key] = value
        if not fields.get("worktree") or "bare" in fields:
            raise WorktreeError("a primary Git checkout is required")
        ref = fields.get("branch", "")
        branch = ref.removeprefix("refs/heads/") if ref.startswith("refs/heads/") else ""
        trees.append(Worktree(Path(fields["worktree"]), branch, fields.get("HEAD", ""),
                              "locked" in fields or "prunable" in fields))
    return trees


def verify_checkout(tree: Worktree, primary: Worktree) -> None:
    if not tree.branch or not tree.head:
        raise WorktreeError(f"expected a checked out local branch at {tree.path}")
    if not tree.path.is_dir() or tree.path.is_symlink():
        raise WorktreeError(f"missing or unsafe worktree directory: {tree.path}")
    top = output(tree.path, "rev-parse", "--show-toplevel")
    common = ("rev-parse", "--path-format=absolute", "--git-common-dir")
    if (Path(top).resolve() != tree.path.resolve()
            or (tree != primary and
                Path(output(tree.path, *common)).resolve() != Path(output(primary.path, *common)).resolve())
            or output(tree.path, "symbolic-ref", "HEAD") != f"refs/heads/{tree.branch}"
            or output(tree.path, "rev-parse", "--verify", "HEAD") != tree.head):
        raise WorktreeError(f"Git worktree registration changed or does not match {tree.path}")


def check_target(trees: list[Worktree], target: Worktree) -> None:
    primary = trees[0]
    if target.path == primary.path or target.path.resolve() == primary.path.resolve():
        raise WorktreeError("the primary worktree cannot be the target")
    if (re.fullmatch(r"feature/FD-\d{3,}", target.branch, re.IGNORECASE)
            or (target.path.parent == primary.path / ".wt"
                and re.fullmatch(r"FD-\d{3,}", target.path.name, re.IGNORECASE))):
        raise WorktreeError("use aiw git wt for FD worktrees")
    if target.locked:
        raise WorktreeError(f"worktree is locked or prunable: {target.path}")
    if not target.branch or sum(t.branch == target.branch for t in trees) != 1:
        raise WorktreeError("target must have a unique checked out local branch")
    verify_checkout(target, primary)


def resolve_target(trees: list[Worktree], value: str) -> Worktree:
    if not value.strip():
        raise WorktreeError("specify a worktree path or local branch")
    # A directory alias may resolve to a different checkout from a branch
    # with the same spelling. Always operate on the registered path itself.
    try:
        path = Path(value).expanduser()
        absolute = Path(os.path.abspath(path))
        resolved = path.resolve()
        matches = [tree for tree in trees if tree.branch == value or tree.path == absolute
                   or tree.path.resolve() == resolved]
    except RuntimeError as error:
        raise WorktreeError(f"cannot resolve worktree path {value!r}: {error}") from error
    if not matches:
        raise WorktreeError(f"no registered worktree for {value!r}; inspect git worktree list")
    if len(matches) != 1:
        raise WorktreeError(f"ambiguous worktree {value!r}; specify its absolute path")
    check_target(trees, matches[0])
    return matches[0]


def check_operation(tree: Worktree, *, saving: bool = False) -> bool:
    """Allow save to finish a merge only after its unmerged entries are resolved."""
    if git(tree.path, "ls-files", "--unmerged", "-z").stdout:
        raise WorktreeError(f"resolve and stage all conflicts in {tree.path} first")
    git_dir = Path(output(tree.path, "rev-parse", "--absolute-git-dir"))
    merging = (git_dir / "MERGE_HEAD").exists()
    markers = ("rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD", "REVERT_HEAD",
               "sequencer", "BISECT_START")
    if (merging and not saving) or any((git_dir / name).exists() for name in markers):
        raise WorktreeError(f"finish the Git operation in progress at {tree.path} first")
    return merging


def changed_paths(tree: Worktree, *, ignored: bool = False) -> set[Path]:
    args = ["--no-optional-locks", "status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all",
            "--ignore-submodules=none"]
    if ignored:
        args.append("--ignored=matching")
    return {Path(record[3:]) for record in output(tree.path, *args).split("\0") if record}


def protected_paths(path: Path) -> set[Path]:
    """Status can omit assume-unchanged (lowercase) and skip-worktree (S) entries."""
    paths = set()
    for entry in output(path, "ls-files", "-v", "-z").split("\0"):
        if not entry or not (entry[0].islower() or entry[0] == "S"):
            continue
        relative = Path(entry[2:])
        if entry[0] in {"S", "s"}:
            try:
                (path / relative).lstat()
            except FileNotFoundError:
                # A sparse checkout normally omits these files altogether.
                continue
        paths.add(relative)
    return paths


def require_clean(tree: Worktree, *, removing: bool = False) -> None:
    check_operation(tree)
    protected = protected_paths(tree.path)
    if protected:
        raise WorktreeError(f"cannot verify local contents of {min(protected)} in {tree.path}; "
                            "inspect assume-unchanged and skip-worktree flags with git ls-files -v")
    paths = changed_paths(tree, ignored=removing)
    if paths:
        note = " (including ignored files)" if removing else ""
        raise WorktreeError(f"{tree.path} must be clean{note}; inspect {min(paths)}")


def status(primary: Worktree, target: Worktree) -> None:
    verify_checkout(primary, primary)
    behind, ahead = output(target.path, "rev-list", "--left-right", "--count",
                           f"{primary.head}...{target.head}", "--").split()
    changes = output(target.path, "--no-optional-locks", "status", "--porcelain=v1",
                     "--untracked-files=all", "--ignored=matching", "--ignore-submodules=none")
    hidden = protected_paths(target.path)
    print(f"Worktree: {target.path}")
    print(f"Branch: {target.branch} ({target.head[:12]})")
    print(f"Primary: {primary.branch} ({primary.head[:12]})")
    print(f"Ahead: {ahead}  Behind: {behind}")
    if hidden:
        print(f"Unverified: {len(hidden)} path(s) with index flags. Inspect git ls-files -v.")
    if changes:
        print(changes)


def diff(primary: Worktree, target: Worktree, mode: str | None) -> int:
    verify_checkout(primary, primary)
    # Stream potentially large patches, including their original line endings.
    args = ["git", "--no-pager", "--no-optional-locks", "diff", "--no-ext-diff", "--no-textconv"]
    if mode:
        args.append(mode)
    return subprocess.run([*args, f"{primary.head}...{target.head}", "--"], cwd=target.path).returncode


def save(target: Worktree, message: str) -> None:
    if not message.strip() or "\n" in message or "\r" in message:
        raise WorktreeError("commit message must be a non-empty single line")
    merging = check_operation(target, saving=True)
    if not merging and not changed_paths(target):
        raise WorktreeError(f"no changes to commit in {target.path}")
    git(target.path, "add", "-A")
    print(output(target.path, "commit", "-m", message))


def sync(primary: Worktree, target: Worktree, source: str | None) -> None:
    branch = primary.branch if source is None else source
    if not branch or branch == target.branch:
        raise WorktreeError("specify a different local source branch")
    # Resolve only a literal local branch, never a tag, revision expression or remote.
    ref = f"refs/heads/{branch}"
    git(primary.path, "check-ref-format", ref)
    oid = output(primary.path, "show-ref", "--verify", "--hash", ref)
    require_clean(target)
    print(f"Merging {branch} into {target.branch} at {target.path}.")
    try:
        print(output(target.path, "merge", "--no-edit", "--no-autostash",
                     "--no-overwrite-ignore", "--", oid))
    except WorktreeError as error:
        raise WorktreeError(f"{error}\nInspect git status in {target.path}. "
                            "Resolve and stage conflicts there before saving the merge.") from error


def remove(primary: Worktree, target: Worktree, *, squashed: bool = False, clean_ignored: bool = False) -> None:
    current = worktrees()
    if current[0] != primary or target not in current:
        raise WorktreeError("worktree registration or HEAD changed; cleanup stopped")
    check_target(current, target)
    verify_checkout(primary, primary)
    if any(tree != target and tree.path.is_relative_to(target.path) for tree in current):
        raise WorktreeError("cannot remove a directory containing another registered worktree")
    require_clean(target)
    if not squashed:
        ancestor = git(primary.path, "merge-base", "--is-ancestor", target.head, primary.head,
                       allowed=(0, 1))
        if ancestor.returncode:
            raise WorktreeError(f"{target.branch} is not merged into {primary.branch}; "
                                "worktree and branch preserved")
    if clean_ignored:
        print(output(target.path, "clean", "-fdX"))
    require_clean(target, removing=True)
    os.chdir(primary.path)
    git(primary.path, "worktree", "remove", "--", str(target.path))
    print(f"Removed worktree {target.path}.")
    try:
        if output(primary.path, "show-ref", "--verify", "--hash", f"refs/heads/{target.branch}") != target.head:
            raise WorktreeError("branch changed during cleanup")
        # A verified squash contains the changes but does not retain the source as a parent.
        print(output(primary.path, "branch", "-D" if squashed else "-d", "--", target.branch))
    except WorktreeError as error:
        raise WorktreeError(f"worktree removed; inspect branch {target.branch}: {error}") from error


def merge_tree(path: Path, parent: str, source: str) -> str | None:
    result = git(path, "merge-tree", "--write-tree", parent, source, allowed=(0, 1))
    if result.returncode:
        return None
    return result.stdout.splitlines()[0].decode("ascii")


def delivery_paths(path: Path, before: str, tree: str) -> bytes:
    return git(path, "diff", "--name-only", "--no-renames", "-z", before, tree, "--").stdout


def check_overlap(primary: Worktree, paths: bytes) -> None:
    # Include ignored paths so that checkout cannot silently overwrite local data.
    local = protected_paths(primary.path) | changed_paths(primary, ignored=True)
    parents = {parent for path in local for parent in path.parents}
    for raw in paths.split(b"\0"):
        if raw:
            path = Path(raw.decode("utf-8", "surrogateescape"))
            if path in local or path in parents or any(parent in local for parent in path.parents):
                raise WorktreeError(f"delivery overlaps a local path in {primary.path}: {path}")


def merge(primary: Worktree, target: Worktree, *, clean_ignored: bool = False) -> None:
    verify_checkout(primary, primary)
    check_operation(primary)
    require_clean(target)
    root = primary.path
    subject = f"Squash {target.branch} into {primary.branch}"
    marker = f"Worktree-Source: {target.head}"
    prior = output(root, "log", "--first-parent", "-1", "--format=%H", f"--grep=^{marker}$", "HEAD")
    if prior:
        # A trailer alone is not proof. Reconstruct the original merge before
        # allowing a cleanup retry, even if the primary branch has advanced.
        before = output(root, "show", "-s", "--format=%P", prior)
        if len(before.split()) != 1:
            raise WorktreeError("cannot verify prior squash parent; cleanup stopped")
    else:
        before = primary.head

    tree = merge_tree(root, before, target.head)
    if tree is None:
        if prior or changed_paths(primary):
            raise WorktreeError("merge conflict; primary checkout preserved. "
                                "Use aiw git worktree sync to resolve conflicts in the linked worktree.")
        print("Merge conflict; syncing the primary branch into the linked worktree for resolution.")
        sync(primary, target, primary.branch)
        raise WorktreeError("review the synchronized worktree and rerun aiw git worktree merge")

    paths = delivery_paths(root, before, tree)
    if not paths:
        raise WorktreeError("no changes to squash; use aiw git worktree delete if the branch is already merged")
    check_overlap(primary, paths)
    if prior:
        print(f"Found prior delivery {prior}; verifying before cleanup.")
        delivered = prior
    else:
        # Two-tree checkout retains unrelated changes. Commit only the exact
        # NUL-delimited names, even when the primary index already has staged files.
        verify_checkout(primary, primary)
        git(root, "read-tree", "-m", "-u", before, tree)
        try:
            print(commit_paths(root, paths, subject, marker))
        except WorktreeError as error:
            raise WorktreeError(f"{error}\nInspect the primary index in {root}; "
                                "no reset or cleanup was performed.") from error
        delivered = output(root, "rev-parse", "--verify", "HEAD")
        primary = replace(primary, head=delivered)

    if (output(root, "show", "-s", "--format=%P", delivered) != before
            or output(root, "show", "-s", "--format=%T", delivered) != tree
            or output(root, "show", "-s", "--format=%s", delivered) != subject
            or marker not in output(root, "show", "-s", "--format=%B", delivered).splitlines()):
        raise WorktreeError(f"cannot verify squash {delivered}; worktree and branch preserved")
    try:
        check_operation(primary)
        check_overlap(primary, paths)
        remove(primary, target, squashed=True, clean_ignored=clean_ignored)
    except WorktreeError as error:
        raise WorktreeError(f"squash {delivered} was delivered; cleanup incomplete: {error}\n"
                            "If only ignored files remain, rerun merge with --clean-ignored after reviewing git clean -ndX.") from error


def commit_paths(root: Path, paths: bytes, subject: str, marker: str) -> str:
    result = git(root, "--literal-pathspecs", "commit", "--only", "-m", subject, "-m", marker,
                 "--pathspec-from-file=-", "--pathspec-file-nul", data=paths)
    return result.stdout.decode("utf-8", "replace").rstrip()


def main(args: argparse.Namespace) -> int:
    command = args.command
    try:
        trees = worktrees()
        target = resolve_target(trees, args.target)
        if command == "status":
            status(trees[0], target)
        elif command == "diff":
            return diff(trees[0], target, args.format)
        elif command == "save":
            save(target, args.message)
        elif command == "sync":
            sync(trees[0], target, args.branch)
        elif command == "delete":
            remove(trees[0], target, clean_ignored=args.clean_ignored)
        elif command == "merge":
            merge(trees[0], target, clean_ignored=args.clean_ignored)
        else:
            raise WorktreeError(f"unknown worktree command: {command}")
        return 0
    except (WorktreeError, OSError, ValueError) as error:
        print(f"worktree {command}: {error}", file=sys.stderr)
        return 1

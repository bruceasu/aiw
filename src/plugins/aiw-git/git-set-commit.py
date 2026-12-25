"""Move or create a local Git branch at a specified commit."""
import argparse
import subprocess
import sys

META = {
    "name": "set-commit",
    "short": "將本機分支指向指定提交，預設保留工作文件。",
    "usage": "aiw git set-commit <commit> [branch] [--hard]",
    "args": [
        {"flag": "commit", "description": "Commit ID 或分支名稱。"},
        {"flag": "branch", "description": "目標本機分支，預設目前分支。"},
        {"flag": "--hard", "description": "重設目前分支時丟棄本機修改。"},
    ],
    "examples": ["aiw git set-commit develop", "aiw git set-commit abc123 feature/login --hard"],
}


def git(*args, allowed=(0,)):
    result = subprocess.run(["git", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode not in allowed:
        raise RuntimeError(result.stderr.decode("utf-8", "replace").strip() or
                           f"git {args[0]} failed ({result.returncode})")
    return result


def value(*args):
    return git(*args).stdout.decode("utf-8", "surrogateescape").strip()


def main(argv):
    parser = argparse.ArgumentParser(prog="aiw git set-commit", description=META["short"],
                                     allow_abbrev=False)
    parser.add_argument("commit", help="Commit ID or branch name")
    parser.add_argument("branch", nargs="?", help="Target local branch (default: current)")
    parser.add_argument("--hard", action="store_true", help="Discard local changes when resetting current branch")
    try:
        args = parser.parse_args(argv)
    except SystemExit as error:
        return int(error.code or 0)
    try:
        oid = value("rev-parse", "--verify", "--end-of-options", args.commit + "^{commit}")
        head = git("symbolic-ref", "--quiet", "HEAD", allowed=(0, 1))
        current = head.stdout.decode("utf-8", "surrogateescape").strip().removeprefix("refs/heads/") if head.returncode == 0 else None
        branch = args.branch if args.branch is not None else current
        if not branch:
            raise RuntimeError("Detached HEAD: specify a target branch explicitly.")
        if branch.startswith("-") or branch == "HEAD":
            raise RuntimeError("Invalid local branch name.")
        ref = "refs/heads/" + branch
        git("check-ref-format", ref)
        exists = git("show-ref", "--verify", "--quiet", ref, allowed=(0, 1)).returncode == 0
        if not exists:
            git("switch", "-c", branch, oid)
            action = "Created and switched to"
        elif branch == current:
            git("reset", "--hard" if args.hard else "--mixed", oid)
            action = "Reset"
        else:
            # Native Git refuses to move a branch checked out in another worktree.
            git("branch", "-f", "--", branch, oid)
            action = "Moved"
        print(f"{action} {branch} -> {oid}")
        print("\nTo update the remote branch, if needed:")
        print(f"  git push origin {branch} --force-with-lease")
        print("WARNING: Avoid --force; it can overwrite other users' remote commits.")
        print("--force-with-lease is safer, but still rewrites remote history.")
        return 0
    except (RuntimeError, OSError) as error:
        print(f"set-commit: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

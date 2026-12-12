#!/usr/bin/env python3
"""移除乾淨且已合併的工作樹及本機分支。"""

from pathlib import Path
import runpy
import sys


META = {
    "name": "delete-wt",
    "short": "移除乾淨且已合併的工作樹及本機分支。",
    "long": "只在目標提交已包含於主工作區目前分支時移除。未提交、未追蹤或被忽略的檔案都會阻止清理。",
    "usage": "aiw git delete-wt <target>",
    "args": [
        {"flag": "<target>", "description": "一般工作樹的路徑或完整本機分支名，無需 FD。"},
    ],
    "examples": ["aiw git delete-wt ../login", "aiw git delete-wt feature/login"],
}


def main(argv):
    ops = runpy.run_path(str(Path(__file__).with_name("_worktree_ops.py")))
    return ops["main"](META, argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

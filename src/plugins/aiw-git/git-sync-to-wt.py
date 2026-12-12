#!/usr/bin/env python3
"""將本機分支合併到指定工作樹。"""

from pathlib import Path
import runpy
import sys


META = {
    "name": "sync-to-wt",
    "short": "將本機分支合併到指定工作樹。",
    "long": "預設同步主工作區目前分支的已提交內容。目標必須乾淨。發生衝突時，在目標工作樹解決並暫存後再執行 save-wt。",
    "usage": "aiw git sync-to-wt <target> [branch]",
    "args": [
        {"flag": "<target>", "description": "一般工作樹的路徑或完整本機分支名，無需 FD。"},
        {"flag": "[branch]", "description": "可選的本機來源分支，預設為主工作區目前分支。"},
    ],
    "examples": ["aiw git sync-to-wt feature/login", "aiw git sync-to-wt ../login develop"],
}


def main(argv):
    ops = runpy.run_path(str(Path(__file__).with_name("_worktree_ops.py")))
    return ops["main"](META, argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

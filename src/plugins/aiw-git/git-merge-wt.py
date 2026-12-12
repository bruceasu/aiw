#!/usr/bin/env python3
"""將工作樹的提交合併成主工作區的一個提交。"""

from pathlib import Path
import runpy
import sys


META = {
    "name": "merge-wt",
    "short": "將工作樹的提交合併成主工作區的一個提交。",
    "long": "以主工作區目前分支為目的地。保留無關修改及暫存內容。衝突在目標工作樹解決，驗證 squash 成功後移除工作樹與分支。",
    "usage": "aiw git merge-wt <target>",
    "args": [
        {"flag": "<target>", "description": "一般工作樹的路徑或完整本機分支名，無需 FD。"},
    ],
    "examples": ["aiw git merge-wt feature/login", "aiw git merge-wt ../login"],
}


def main(argv):
    ops = runpy.run_path(str(Path(__file__).with_name("_worktree_ops.py")))
    return ops["main"](META, argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

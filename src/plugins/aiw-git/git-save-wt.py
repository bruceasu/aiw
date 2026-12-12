#!/usr/bin/env python3
"""在指定工作樹暫存並提交修改。"""

from pathlib import Path
import runpy
import sys


META = {
    "name": "save-wt",
    "short": "在指定工作樹暫存並提交修改。",
    "long": "執行 git add -A 和 git commit，包含未追蹤檔案。尚未解決的衝突會阻止提交。",
    "usage": "aiw git save-wt <target> <message>",
    "args": [
        {"flag": "<target>", "description": "一般工作樹的路徑或完整本機分支名，無需 FD。"},
        {"flag": "<message>", "description": "提交訊息，必須為非空單行文字。"},
    ],
    "examples": ["aiw git save-wt feature/login \"Add login form\"", "aiw git save-wt ../login \"Resolve merge\""],
}


def main(argv):
    ops = runpy.run_path(str(Path(__file__).with_name("_worktree_ops.py")))
    return ops["main"](META, argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

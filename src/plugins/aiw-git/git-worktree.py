"""AIW extensions to the native Git worktree command."""

import argparse
from pathlib import Path
import runpy


# The dispatcher uses these exact keys before attempting to handle help.
EXTENSIONS = {
    "new": ("建立工作樹，可選擇搬移目前修改。", "feature/login ../login"),
    "status": ("查看目標相對主工作區的提交進度及本機修改。", "feature/login"),
    "diff": ("查看從共同祖先到目標分支的已提交差異。", "../login --stat"),
    "save": ("在目標執行 git add -A 並提交，包含未忽略的新檔案。", '../login "Add login form"'),
    "sync": ("將本機分支合併到乾淨的目標工作樹，衝突留在目標處理。", "feature/login develop"),
    "merge": ("向主工作區目前分支提交 squash，驗證後移除目標和分支。", "../login"),
    "delete": ("移除乾淨且已合併到主工作區目前分支的工作樹及本機分支。", "feature/login"),
}

META = {
    "name": "worktree",
    "short": "管理一般 Git 工作樹。用 aiw git help worktree 查看擴充指令。",
    "long": (
        "下列擴充無需 FD。add、list、remove 等原生命令、未知名稱和 worktree --help 都直接交給 Git。"
        "使用 aiw git worktree <擴充指令> --help 查看參數。FD 工作樹請用 aiw git wt。"
    ),
    "usage": "aiw git worktree <subcommand> [args...]",
    "extensions": tuple(EXTENSIONS),
    "args": [{"flag": name, "description": summary} for name, (summary, _) in EXTENSIONS.items()],
    "examples": [f"aiw git worktree {name} {example}" for name, (_, example) in EXTENSIONS.items()]
                + ["aiw git worktree list --porcelain"],
}


def parser_for(command):
    summary, example = EXTENSIONS[command]
    prog = f"aiw git worktree {command}"
    parser = argparse.ArgumentParser(prog=prog, description=summary, allow_abbrev=False,
                                     add_help=False, epilog=f"範例  {prog} {example}")
    parser.add_argument("-h", "--help", "-help", "-?", action="help", help="顯示這個指令的說明。")
    if command == "new":
        parser.add_argument("branch", metavar="<branch>", help="要建立或檢出的本機分支名。")
        parser.add_argument("path", metavar="<path>", help="新工作樹目錄，相對路徑從目前目錄起算。")
        start = parser.add_mutually_exclusive_group()
        start.add_argument("--base", metavar="REV", help="新分支的起點，預設為 HEAD。")
        start.add_argument("--existing", action="store_true", help="檢出已有的本機分支。")
        parser.add_argument("--move-changes", action="store_true",
                            help="搬移目前已追蹤及未追蹤的修改，保留備份 stash。")
        return parser

    parser.add_argument("target", metavar="<target>", help="已登記的工作樹根目錄或完整本機分支名。")
    if command in {"merge", "delete"}:
        parser.add_argument("--clean-ignored", action="store_true",
                            help="允許在安全驗證後刪除目標工作樹的 ignored 文件。")
    if command == "save":
        parser.add_argument("message", metavar="<message>", help="非空單行提交訊息。衝突須先解決並暫存。")
    elif command == "sync":
        parser.add_argument("branch", nargs="?", help="本機來源分支，預設為主工作區目前分支。")
    elif command == "diff":
        mode = parser.add_mutually_exclusive_group()
        mode.add_argument("--stat", dest="format", action="store_const", const="--stat", help="只顯示統計。")
        mode.add_argument("--name-only", dest="format", action="store_const", const="--name-only",
                          help="只列出檔名。")
    return parser


def main(argv):
    command = argv[0]
    try:
        args = parser_for(command).parse_args(argv[1:])
    except SystemExit as error:
        return int(error.code or 0)
    helper = "_worktree_new.py" if command == "new" else "_worktree_ops.py"
    ops = runpy.run_path(str(Path(__file__).with_name(helper)))
    args.command = command
    return ops["main"](args)

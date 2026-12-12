# 一般 Git 工作樹

`aiw git worktree` 可以直接管理一般 Git 分支和工作樹，無需建立 FD 或 `.ai/fd/`。用原生 `git worktree add` 建立的工作樹也適用。已有 FD 的工作樹請使用 [`aiw git wt`](cli-reference.md#8-aiw-git-wt-subcommand)。

## 從建立到合併

假設主工作區目前在 `develop`。先把新分支檢出到相鄰目錄。

```powershell
aiw git worktree new feature/login ../login
aiw git worktree list
```

在 `../login` 修改檔案，然後回到主工作區。先查看未提交的變動，提交後同步主分支，再查看這次要交付的已提交差異。

```powershell
aiw git worktree status ../login
aiw git worktree save ../login "完成登入表單"
aiw git worktree sync feature/login
aiw git worktree diff feature/login --stat
aiw git worktree diff ../login
```

**合併前請核對主工作區目前的分支。** `new --base` 只決定建立時的起點。如果主工作區已切換到 `release`，以下指令就會交付到 `release`。

```powershell
aiw git worktree merge ../login
```

若主工作區仍在 `develop`，成功後它會多一個 squash 提交。驗證通過後，`../login` 和本機分支 `feature/login` 會自動移除。

## 擴充指令

下表的指令都接在 `aiw git worktree` 後面。用 `aiw git help worktree` 查看清單，用 `aiw git worktree new --help` 或 `aiw git help worktree new` 查看個別用法。

| 指令 | 行為 |
|---|---|
| `new <branch> <path>` | 從目前的 HEAD 建立分支和工作樹。可用 `--base REV` 指定起點，或用 `--existing` 檢出已有的本機分支。目錄必須尚未建立，倉庫內的目錄須已被 Git 忽略。 |
| `status <target>` | 顯示路徑、分支、相對主工作區領先和落後的提交數，以及 Git 短格式狀態。包括未追蹤的 `??`、被忽略的 `!!` 和可能隱藏修改的索引旗標提示。 |
| `diff <target>` | 從共同祖先比較至目標 HEAD，不含未提交的修改。可用 `--stat` 查看統計，或用 `--name-only` 只列檔名。 |
| `save <target> "<message>"` | 在目標執行 `git add -A` 和提交，包含未被忽略的新檔案。訊息須為非空單行文字。 |
| `sync <target> [branch]` | 將主工作區目前分支或指定本機分支的已提交內容合併進乾淨的目標工作樹。 |
| `merge <target>` | 將目標分支的改動合併成主工作區的一個提交。核對父提交、結果樹和來源版本後清理目標。 |
| `delete <target>` | 移除已合併的乾淨工作樹及對應本機分支。目標提交必須已是主工作區目前提交的祖先或與它相同。 |

`new` 可加 `--move-changes` 搬移目前工作區已追蹤及未追蹤的修改。操作會保留備份 stash。請先核對兩邊的狀態和備份內容。

`<target>` 可以是工作樹根目錄的絕對路徑、相對於目前目錄的路徑，或完整的本機分支名稱，例如 `feature/login`。路徑含空格時要加引號。若路徑或目錄連結與分支名分別指向不同工作樹，請改用已登記的絕對路徑。任意子目錄和分支名稱的縮寫都不能用來定位。

指定目標時只接受同一倉庫中已登記、已檢出本機分支的一般附加工作樹。主工作區、分離 HEAD、鎖定的工作樹和 FD 專用的 `feature/FD-<編號>` 或 `.wt/FD-<編號>` 都會被拒絕。`status`、`diff` 和 `merge` 也需要主工作區已檢出本機分支。

## 原生 Git 與舊指令遷移

只有上表七個名稱會啟用擴充。其餘用法，包括未知子命令、單獨的 `worktree` 和 `worktree --help`，都會交給本機的 [Git worktree](https://git-scm.com/docs/git-worktree)。參數、輸出及退出碼由 Git 處理。

```powershell
aiw git worktree add -b feature/export ../export
aiw git worktree list --porcelain
aiw git worktree lock --reason "離線工作" ../export
aiw git worktree unlock ../export
aiw git worktree remove ../export
```

**原生 `remove` 會保留分支。** 它遵循 Git 自己的刪除規則，不會套用 AIW 的合併檢查。要連同已合併的本機分支一起清理，使用 `aiw git worktree delete <target>`。

升級後請更新腳本。原有的 `aiw git new-wt`、`save-wt`、`sync-to-wt`、`merge-wt`、`delete-wt` 分別改為 `aiw git worktree new`、`save`、`sync`、`merge`、`delete`。外掛不再註冊舊名稱，也沒有 `wt-*` 捷徑。

## 遇到衝突或清理失敗

- **有未提交修改。** 先在目標工作樹完成提交。會移除目錄的操作也會檢查被忽略的檔案。可用 `git -C ../login status --ignored` 查看需要保留的內容。
- **Git 顯示乾淨但操作被拒絕。** 用 `git -C ../login ls-files -v` 查看小寫標記或 `S`。若 `assume-unchanged` 或 `skip-worktree` 可能隱藏本機內容，工具會保留旗標並停止同步、交付或刪除。主工作區有這類路徑時，只會阻止與其重疊的交付。請先確認檔案內容和原本的 Git 設定。
- **主工作區有其他改動。** 無關的暫存、未暫存和未追蹤檔案會保留。交付路徑與本機改動重疊時，合併會在寫入前停止。若分支內容有衝突且主工作區仍有改動，可以單獨用 `worktree sync` 在目標工作樹處理。
- **分支內容有衝突。** 主工作區乾淨時，`worktree merge` 會把主分支合併到目標工作樹，讓衝突留在目標。用 `git -C ../login status` 檢查，解決衝突並用 `git -C ../login add <檔案>` 標記後，執行 `aiw git worktree save ../login "解決合併衝突"`，再執行 `aiw git worktree merge ../login`。
- **提交失敗。** 查看主工作區的 `git status` 和 `git diff --cached`。合併檔案可能已暫存。指令不會自動重設或暫存到 stash。
- **已交付但未清理完成。** 先查看 `aiw git worktree list` 和交付提交的 `Worktree-Source`。若目標工作樹仍在且來源提交未變，重試 `worktree merge` 會先重算並核對先前的 squash。若工作樹已移除而分支仍在，請先核對分支指向和交付結果，避免重複合併。

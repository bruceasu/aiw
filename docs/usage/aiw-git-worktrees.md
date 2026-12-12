# 一般 Git 工作樹

在沒有 FD 的倉庫中，可以用 `aiw git new-wt` 建立分支和工作樹，再用以下四個指令管理。原生 `git worktree add` 建立的工作樹也適用。這些指令直接讀取 Git 的登記資料，無需建立 `.ai/fd/`。

## 從建立到合併

假設主工作區目前在 `develop`。在主工作區執行以下指令，把新分支放在相鄰目錄。

```powershell
aiw git new-wt feature/login ../login
git worktree list
```

在 `../login` 完成修改，然後從主工作區執行以下指令。

```powershell
aiw git save-wt ../login "完成登入表單"
aiw git sync-to-wt feature/login
git worktree list
aiw git merge-wt ../login
```

成功後，`develop` 會多一個 squash 提交。驗證通過後，`../login` 和本機分支 `feature/login` 會自動移除。

**合併前請核對主工作區目前的分支。** 例如，若主工作區已從 `develop` 切換到 `release`，`merge-wt` 會交付到 `release`。`new-wt --base` 只決定建立時的起點。

## 指令與參數

| 指令 | 行為 |
|---|---|
| `aiw git save-wt <target> "<message>"` | 只在目標工作樹執行 `git add -A` 和提交。包括未追蹤的檔案。訊息須為非空單行文字。 |
| `aiw git sync-to-wt <target> [branch]` | 將主工作區目前分支或指定本機分支的已提交內容合併進乾淨的目標工作樹。 |
| `aiw git merge-wt <target>` | 將目標分支的改動合併成主工作區的一個提交。核對父提交、結果樹和來源版本後清理目標。 |
| `aiw git delete-wt <target>` | 移除已合併的乾淨工作樹及對應本機分支。目標提交必須已是主工作區目前提交的祖先或與它相同。 |

`<target>` 可以是工作樹根目錄的絕對路徑、相對於目前目錄的路徑，或完整的本機分支名稱，例如 `feature/login`。路徑含空格時要加引號。若路徑或目錄連結與分支名分別指向不同工作樹，請改用已登記的絕對路徑。任意子目錄和分支名稱的縮寫都不能用來定位。

只接受同一倉庫中已登記、已檢出本機分支的一般附加工作樹。主工作區、分離 HEAD、鎖定的工作樹和 FD 專用的 `feature/FD-<編號>` 或 `.wt/FD-<編號>` 都會被拒絕。FD 工作樹請繼續使用 [`aiw git wt`](cli-reference.md#8-aiw-git-wt-subcommand)。

可指定同步來源，或在已經用 Git 合併分支後單獨清理工作樹。

```powershell
aiw git sync-to-wt ../login release
aiw git delete-wt ../already-merged
aiw git help merge-wt
aiw git save-wt --help
```

## 遇到衝突或清理失敗

- **有未提交修改。** 先在目標工作樹完成提交。會移除目錄的操作也會檢查被忽略的檔案。可用 `git -C ../login status --ignored` 查看需要保留的內容。
- **Git 顯示乾淨但操作被拒絕。** 用 `git -C ../login ls-files -v` 查看小寫標記或 `S`。若 `assume-unchanged` 或 `skip-worktree` 可能隱藏本機內容，工具會保留旗標並停止同步、交付或刪除。主工作區有這類路徑時，只會阻止與其重疊的交付。請先確認檔案內容和原本的 Git 設定。
- **主工作區有其他改動。** 無關的暫存、未暫存和未追蹤檔案會保留。交付路徑與本機改動重疊時，合併會在寫入前停止。若分支內容有衝突且主工作區仍有改動，可以單獨用 `sync-to-wt` 在目標工作樹處理。
- **分支內容有衝突。** 主工作區乾淨時，`merge-wt` 會把主分支合併到目標工作樹，讓衝突留在目標。用 `git -C ../login status` 檢查，解決衝突並用 `git -C ../login add <檔案>` 標記後，執行 `aiw git save-wt ../login "解決合併衝突"`，再執行 `aiw git merge-wt ../login`。
- **提交失敗。** 查看主工作區的 `git status` 和 `git diff --cached`。合併檔案可能已暫存。指令不會自動重設或暫存到 stash。
- **已交付但未清理完成。** 先查看 `git worktree list` 和交付提交的 `Worktree-Source`。若目標工作樹仍在且來源提交未變，重試 `merge-wt` 會先重算並核對先前的 squash。若工作樹已移除而分支仍在，請先核對分支指向和交付結果，避免重複合併。

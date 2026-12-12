# FD-125: 統一 Git worktree 擴充命令並保留原生轉發

**Status:** Complete
**Revision:** 3
**Priority:** Medium
**Review policy:** Independent
**Evidence policy:** Markdown

## Problem

一般工作樹的建立、儲存、同步、合併和刪除分散在五個頂層指令。使用者要在同一個 `aiw git worktree` 入口使用這些操作和原生 Git，並在合併前查看分支進度及差異。

## Solution

只在第一個子命令精確匹配 `new`、`save`、`sync`、`merge`、`delete`、`status` 或 `diff` 時執行 AIW 操作。其他參數組合從既有轉發路徑交給原生 Git，先於外掛的一般說明攔截。用 `aiw git help worktree` 查看擴充說明。

使用者明確選擇移除五個舊名稱，不增加 `wt-*` 捷徑。這是公開 CLI 變更，採用獨立審查。FD 專用的 `aiw git wt` 保留。

## Scope

範圍包含 Git 外掛、一般工作樹的離線回歸測試、說明、使用指南及穩定規格。在目前工作區本地實作、提交、審查與歸檔。保留原有分支及索引保護，不改 FD 流程、不安裝、不推送。

## Work items

- [x] 1.1 集中五個一般工作樹操作和分層說明，原生及未知參數完整轉發。
- [x] 1.2 新增唯讀狀態及已提交差異，沿用目標檢查。
- [x] 1.3 更新指南、CLI 參考、README、穩定規格與回歸測試。
- [x] 1.4 核對差異和呼叫路徑、編譯並執行授權的測試，記錄證據。

## Acceptance

- 原生的 `add`、`list`、`remove` 等、未知子命令、沒有子命令及原生說明保留 Git 的原始引數、標準串流和退出碼。參數中出現擴充名稱不影響路由。
- 擴充的說明及錯誤均採用新名稱。錯誤參數不得改交 Git。舊入口及 `wt-*` 不再由 AIW 註冊。
- 支援已登記路徑或完整本機分支名。保留原有衝突處理、主工作區修改保護、刪除前祖先檢查及 squash 驗證。
- 狀態呈現相對主工作區的提交進度及工作樹修改。差異只涵蓋從共同祖先到目標提交的變動。兩者不應改動工作樹、索引或提交。

## Verification

- 使用者授權本地 FD 流程和一次 `python -B -m unittest discover -s tests -p test_generic_worktrees.py`。Windows 上在隔離的臨時倉庫執行，13 項通過，24.779 秒，退出碼 0。
- 測試對應 Git 物件為 `aiw-git.py` 057d90db2ad2、`git-worktree.py` fefaf485c410、`_worktree_new.py` 5068b67264d2、`_worktree_ops.py` f0460e48d283、`test_generic_worktrees.py` 8a6fbbcadc82。用 `python -B -c` 對這五份源碼逐一呼叫 `compile(..., 'exec')`，記憶體編譯通過。
- 以 `git diff --cached --full-index --unified=1` 核對本 FD 的差異。從 Go 的 `dispatchPlugin` 追蹤至 Python 的名稱發現、說明和轉發。既有目錄打包規則會包含兩個私有模組。核對七個擴充與原生名稱沒有交集。
- 真實 Git 比較 `list --porcelain -z`、`-h` 與未知名稱的標準輸出、錯誤及退出碼。實測 `add` 和 `remove`，以及七個擴充、索引位元組和 HEAD 保持、衝突恢復、備份 stash 和清理保護。其餘原生指令及 `--help` 的引數以模擬呼叫檢查，未啟動外部說明檢視器。
- 未執行全套測試、打包、安裝或推送。原生子命令由本機 Git 決定行為。日後 Git 若加入與擴充同名的子命令，需要重新檢視名稱，仍可直接執行 `git worktree`。
- 公開 CLI 變更已通過[獨立審查](reviews/FD-125-review-1.md)。審查以 `9ddf790..d298977` 為範圍，核對原生轉發、目標保護、唯讀查詢和測試證據，沒有待修正項目。

## TODO

獨立審查已完成，交由 PM 辦理本地歸檔。

## Sources

- Issue: none

- `openspec/specs/cli-and-plugins/spec.md`
- `openspec/specs/command-help-consistency/spec.md`
- [Git worktree 原生命令](https://git-scm.com/docs/git-worktree)

**Completed:** 2026-12-12
**Disposition reason:** 已統一一般工作樹入口，保留原生 Git 轉發及 FD 介面。13 項回歸、記憶體編譯與獨立審查通過。

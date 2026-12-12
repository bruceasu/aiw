# FD-124: Manage ordinary Git worktrees without an FD

**Status:** Complete
**Revision:** 5
**Priority:** Medium
**Review policy:** Independent
**Evidence policy:** Markdown

## Problem

`aiw git new-wt` 能在沒有 FD 的倉庫建立一般工作樹。使用者希望直接儲存、同步、合併和清理這些工作樹。目前 `aiw git wt` 的相應操作要求 FD 編號和指定的工作區結構。

## Solution

沿用 Git 外掛的子命令發現與說明機制。由 Git 的工作樹清單取得實際路徑、分支和提交，集中核對目標與操作狀態。四個指令共用這些檢查，保留原有 FD 指令及工作區記錄。

### 設計取捨

- 若讓四個名稱直接轉呼叫 `git wt`，仍須產生 FD 設計文件和工作區記錄。改用 Git 自身的登記資料，可以同時處理 `new-wt` 和原生 Git 建立的工作樹，且保留原有 FD 安全檢查。
- 使用四個可自動發現的入口和一個私有模組。入口提供指令用法與範例，私有模組處理 Git 操作、錯誤及目標核對。外掛按整個目錄打包，不需更動派發器或安裝清單。
- 合併前先計算結果樹，確認主工作區的既有修改不會被覆蓋。遇內容衝突時保留主工作區，讓使用者在目標工作樹處理衝突。驗證提交時核對父提交、結果樹及來源提交。失敗時明確區分未交付和已交付但清理未完成。
- 使用者選擇以路徑或本機分支名定位，兩者匹配不同工作樹就停止。以 Git 清單中的主工作區目前分支作為同步預設來源及合併目的地。無需追溯建立時的分支。

## Scope

增加 `save-wt`、`delete-wt`、`merge-wt` 和 `sync-to-wt`，對應提交、刪除、本機 squash 交付與同步。更新使用說明、穩定規格和相關回歸用例。無需建立 FD 或額外登記檔，不改變 `new-wt` 和 FD 的生命週期，不推送或存取遠端。

## Work items

- [x] 1.1 從 Git 讀取工作樹清單，核對真實目錄、分支與提交，保護主工作區與 FD 工作區。
- [x] 1.2 實作安全刪除、squash 合併、交付驗證及清理，保留失敗時的恢復依據。
- [x] 1.3 補齊四個指令的說明、範例、文件、規格與離線回歸用例。
- [x] 1.4 核對實際變更、執行編譯檢查並準備獨立審查證據。
- [x] 1.5 實作目標選擇、儲存與同步，按已確認的 CLI 用法接入四個入口。
- [x] 1.6 依首輪審查加強特殊索引標記的保護，並拒絕目錄連結與分支指向不同工作樹的情況。

## Acceptance

- 在沒有 FD 的 Git 倉庫可接續 `new-wt` 操作既有工作樹。目標不明、未登記、為主工作區或 FD 專用工作區時，必須在修改前停止。
- `save-wt <target> <message>` 只暫存並提交目標工作樹的修改。`sync-to-wt <target> [branch]` 只合併本機分支，衝突時保留目標工作樹的解決現場。
- `delete-wt <target>` 僅移除乾淨且已合併到主工作區目前分支的工作樹與分支。未合併的提交須保留。
- `merge-wt <target>` 建立單一 squash 提交，不得把主工作區原有的暫存或未提交修改帶入提交。清理工作樹與分支前須確認交付內容、來源與分支仍匹配。

## Verification

- 公開 CLI 與 Git 寫入會影響分支、索引及檔案，採用獨立審查。
- 檢查 `aiw-git.py` 的檔名發現及 META 說明機制。四個 `git-*.py` 入口共用 `_worktree_ops.py`。依 `scripts/package_definitions.py` 及 `build.py` 的目錄與指南收錄規則，無需新增安裝步驟。
- 使用者授權本地 FD 提交、獨立審查和歸檔，並授權一次 `python -B -m unittest discover -s tests -p test_generic_worktrees.py`。Windows 上 6 項通過，14.739 秒，退出碼 0。測試將派發器和相關外掛複製到臨時目錄，隔離使用者 Git 配置及 hooks，僅在臨時倉庫操作。
- 實測路徑與分支名、名稱歧義、主工作區與 FD 分支拒絕、說明、刪除保護、預設和指定來源同步、主工作區暫存和未暫存修改保留、衝突解決後交付、偽造來源標記拒絕及已交付後重試清理。
- 用 `python -B -c` 的 `compile()` 在記憶體編譯四個入口、共用模組及測試檔，退出碼 0。根目錄編譯腳本只涵蓋 Go。原始結果保留在本次會話。未執行全庫測試、Linux 實測、打包、安裝、發布或推送。
- 用 `git diff --cached --full-index --unified=1` 核對基於 `5e36306` 的 13 個檔案。測試版本對應共用模組 `d7e7138190d4`、四個入口 `50acb5eb8209`、`5959833865a0`、`798056d358dc`、`1c3ea1e16f0e` 和用例 `3151f6034db5` 的 Git blob。
- Git 的提交與清理分成多步驟。若本機 hook 拒絕提交或系統中斷，須依輸出核對暫存區、提交及剩餘工作樹，指令不會強制重設使用者的修改。
- [首輪獨立審查](reviews/FD-124-review-1.md) 檢查了 `5f5a4dd`，要求修正索引標記隱藏本機改動及目錄連結造成的目標歧義。
- Worker 會話 `fd124-worker-67bd90a1` 處理 `FD-124-000003-changes-requested`，補上兩項保護及文件。使用者另行授權同一命令復跑一次，9 項全部通過。詳見[修訂及驗證記錄](reports/FD-124-implementation.md)。
- [集中獨立複核](reviews/FD-124-review-2.md) 通過。已核對 `7299c38` 的索引旗標保護、主工作區交付重疊檢查、目錄連結歧義和新增用例。實體目錄連結未實測。

## TODO

獨立複核已通過，待本地歸檔。不推送。

## Sources

- Issue: none
- 使用者要求一般工作樹的四個 Git 子命令。參考 FD-116、FD-051、FD-107 和 openspec/specs/ 下 cli-and-plugins、command-help-consistency、aiw-packages 的穩定規格。

**Completed:** 2026-12-12
**Disposition reason:** 一般 Git 工作樹四個指令、文件與安全保護已完成，9 項測試與獨立複核通過。

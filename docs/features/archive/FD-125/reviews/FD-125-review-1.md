# FD-125 獨立審查

結論為通過。未發現違反驗收條件的缺陷或需要修正的設計問題。

- 審查會話為 `fd125-review-d298977-r1`。來源事件為 `FD-125-000002-review-requested`，對應 FD 修訂 2。
- 比較 `9ddf790..d298977` 的 16 個檔案。工作區只有申請審查所需的 FD 更新，未發現實作漂移。

## 判斷依據

- `src/plugins/aiw-git/aiw-git.py` 在處理一般說明旗標前，只比對 `git-worktree.py` 登記的七個確切名稱。其他用法沿用原始參數和標準串流，傳回 Git 退出碼。已知擴充的錯誤由其解析器處理。五個舊入口已移除，FD 專用的 `git-wt.py` 維持原狀。
- `_worktree_new.py` 保留建立和備份邏輯。`_worktree_ops.py` 先核對登記路徑、分支和提交，沿用主工作區、FD、索引、合併及刪除保護。狀態按主工作區及目標的提交計數，差異以兩個已核對的提交比較，兩者停用可選索引鎖。
- README、`docs/usage/aiw-git-worktrees.md`、CLI 參考及兩份穩定規格對擴充說明、原生轉發和舊名稱移除的描述一致。
- `tests/test_generic_worktrees.py` 直接對照原生 Git 的兩條輸出串流及退出碼，另有模擬引數、前後索引位元組與 HEAD、衝突保留和清理斷言。已核對實作及測試五個 Git 物件與 FD 記錄相符。實作會話的記憶體編譯通過，Windows 聚焦測試 13 項通過，24.779 秒，退出碼 0。

## 範圍與限制

本會話執行 `aiw fd show FD-125`、`aiw fd claim`、`git status --short --branch`、`git log -1 --oneline`、`git diff --full-index -U1 9ddf790 d298977`、`Get-Content`、`Select-String`、`rg` 和 `aiw fd emit --help`，以 `aiw fd emit` 交回結果。未另跑測試、編譯、打包或安裝。原生 `--help` 的外部檢視器及其他作業系統未實測。日後 Git 如新增同名命令，使用者仍可直接呼叫原生 Git。

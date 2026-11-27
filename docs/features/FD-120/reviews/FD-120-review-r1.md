# FD-120 獨立靜態審查

- 結果：Changes requested
- 來源事件：`FD-120-000002-review-requested`
- 審查 Session：`codex-fd120-reviewer-independent-20261127`
- 審查版本：FD Revision 2，工作區差異以 `9e15a06a656774f7b2ffc4e1edc4ec91e977f6c4` 為基準。

## 發現

1. **P1，選取範圍外的內容可能被匯出。** `src/plugins/aiw-git/git-patch.py:102` 把 `git ls-files` 所選的未追蹤路徑直接傳給 `git diff --no-index -- /dev/null PATH`。Git 的 `fixup_paths()` 用 `stat()` 辨識目錄。若 `PATH` 是指向目錄的符號連結，Git 將第二個參數改為 `PATH/null`。如目標目錄恰有名為 `null` 的檔案，補丁可能讀入該檔案，包含忽略規則本應排除的內容或工作區以外的內容。若無同名檔案，則會報錯。這違反只匯出符合選取規則的未追蹤檔案的驗收條件。產生 diff 前應以不解參照的方式檢查路徑類型，對有此風險的輸入安全拒絕或保留符號連結本身。
2. **P2，檔名 `-` 被當成標準輸入。** `src/plugins/aiw-git/git-patch.py:105` 將 repo 根目錄的合法檔名 `-` 原樣傳入 Git。Git 的 no-index 路徑處理即使在 `--` 後也把單一連字號解讀為標準輸入，因此可能等待輸入或讀到錯誤內容。對精確等於 `-` 的路徑傳入 `./-`。

## 範圍與證據

已檢查兩種模式及現有模式的參數驗證、標準忽略規則、二進位輸出、重疊路徑去重、錯誤寫入邊界、FD、使用說明與穩定規格。審查使用 `Get-Content`、`rg`、`git rev-parse HEAD`、`git status --short`、`git diff --stat` 和 scoped `git diff`。Git 路徑判斷的靜態依據為對話中已提供的 [Git diff-no-index.c](https://github.com/git/git/blob/master/diff-no-index.c) 的 `fixup_paths()` 與 no-index 路徑處理。保留既有無關的 FD-119 和 aiw-chglog。未執行測試、改動後的補丁命令、額外編譯、網路請求或 Git 寫入，Windows 實際補丁行為未執行驗證。

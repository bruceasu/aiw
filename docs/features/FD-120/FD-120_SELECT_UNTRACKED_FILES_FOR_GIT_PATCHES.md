# FD-120: Select untracked files for Git patches

**Status:** In Progress
**Revision:** 3
**Priority:** Medium
**Review policy:** Independent
**Evidence policy:** Markdown

## Problem

使用者需要以參數選擇將未追蹤檔案加入 PATCH，或單獨匯出這些檔案。

## Solution

以可重複的 `--include-untracked PATH` 選擇路徑。搭配 `--untracked-only` 時只匯出新檔案。兩種模式以 Git 的標準忽略規則篩選。直接從工作區產生新增檔案的二進位 diff，不寫入暫存區。

## Scope

更新 patch create、用法及穩定規格。現有 apply 流程和未指定新選項的行為沿用原規則。

## Work items

- [x] 1.1 實作未追蹤檔案篩選與兩種輸出模式。
- [x] 1.2 更新說明與規格，完成語法編譯。

## Acceptance

- 路徑可重複指定，重疊範圍不會重複產生條目。明確指定的忽略檔案也排除。
- 混合模式可搭配預設或 `--worktree`，並拒絕 `--staged` 及提交範圍。單獨匯出必須指定至少一個路徑且不能搭配 tracked diff 模式。
- 空補丁及同一路徑已被 tracked diff 使用的衝突，皆在寫入輸出前回報。

## Verification

- Python `compile()` 對 `git-patch.py` 在記憶體內編譯通過。以 `git diff` 靜態核對 CLI、補丁來源與文件。
- 未執行測試、實際補丁匯出或打包。
- 獨立審查第一輪要求修正目錄符號連結及檔名 `-` 的 Git no-index 路徑處理，詳見 [審查報告](reviews/FD-120-review-r1.md)。
- 已加入目錄符號連結與特殊檔案拒絕條件，並將根目錄檔名 `-` 以 `./-` 傳給 Git。修正後再次執行 Python 記憶體語法編譯並通過。

## TODO

%% NEEDS_INPUT: 依本倉庫資源預算，等候授權一次只核對上述兩項修正的獨立靜態複審。未歸檔或提交。

## Sources

- Issue: none

- `openspec/specs/cli-and-plugins/spec.md`

# FD-127: Simplify archive checks and runtime lookup

**Status:** In Progress
**Revision:** 1  
**Priority:** Medium
**Review policy:** Self
**Evidence policy:** Markdown

## Problem

FD 歸檔重複檢查同一種 Reviewer 回執，例行自查與歷史審查政策交錯。Python 和 Node 各自查找相同的設定來源，修改優先順序時要維護兩份邏輯。

## Solution

歸檔時一次決定是否需要 Reviewer 通過記錄，沿用各政策的既有驗證。兩種外掛共用顯式解譯器查找，透過原有入口套用各自的預設選擇。

## Scope

FD 歸檔驗證、實作交接政策與說明，以及 Go 外掛的解譯器查找。保留現行 TOML 子集解析與容錯、命令介面、歷史 Tester 與 Dual 證據、強制歸檔審計。FD-126 的驗證仍是另一項待辦。

## Work items

- [x] 1.1 整理 FD 自查及獨立審查的歸檔條件。
- [x] 1.2 共用 Python 和 Node 的顯式設定查找。
- [x] 1.3 重用實作交接的審查歷史查找結果，修正術語及指南中的預設證據、交接與交付順序。

## Acceptance

自查、獨立審查、強制歸檔及 Closed／Deferred 沿用原有結果。環境變數、使用者設定、程式目錄設定及預設解譯器的優先順序一致。顯式無效路徑仍回報錯誤，空值仍沿用下一個來源。

例行交接仍交給 PM，需獨立複核的交接交給 Reviewer，歷史 Tester 保留原路由；已有審查歷史的 FD 不可降為 Self。指南與規格的工作區、證據及交付順序一致。

## Verification

- `git diff --check` 通過。`python -B -c` 使用內建 `compile` 檢查 `src/plugins/aiw-fd.py`，通過。
- `GOPROXY=off`、`GOSUMDB=off` 時執行 `python -B scripts/compile.py`，`aiw` 和 `aiw-req` 編譯通過。
- 獨立靜態複核核對歸檔結果、錯誤及外掛設定優先順序，未發現問題。沿用 Self，變更限於實作中的重複判斷及查找，無介面或資料格式變動。未執行測試或成品打包。
- 1.3 更新後重跑 `python -B -c` 的 Python 記憶體編譯及 `git diff --check`，均通過。靜態核對 Self、Independent、歷史 Tester 及已存在審查回執的交接路由。與穩定規格比對兩份指南的證據預設及先歸檔再 squash 的順序。此項沒有 Go 變更，未另跑 Go 編譯或執行測試。

## TODO

- 實作與靜態、編譯檢查已完成。變更留在目前工作區。

## Sources

- Issue: none

- [FD 歸檔規格](../../../openspec/specs/fd-workflow/spec.md)
- [外掛解譯器設定](../../usage/cli-reference.md#python-interpreter-configuration)

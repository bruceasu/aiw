# FD-130: Share optional plugin manifest lookup

**Status:** In Progress
**Revision:** 1  
**Priority:** Medium
**Review policy:** Self
**Evidence policy:** Markdown

## Problem

外掛查找和說明清單各自先檢查 `plugin.toml` 是否存在，再開檔解析。兩條路徑重複處理檔案不存在與讀取失敗。

## Solution

讓既有 manifest 讀取函式區分檔案不存在與實際讀取或解析錯誤，兩個呼叫點共用。外掛查找直接讀取候選目錄，略過額外的目錄狀態查詢。

## Scope

Go 外掛查找、外掛說明清單的 manifest 共用讀取，以及聚焦回歸。沿用搜尋順序、PATH 回退、manifest 驗證和入口路徑檢查。

## Work items

- [x] 1.1 共用可選 manifest 的讀取及錯誤處理。
- [x] 1.2 驗證缺少、有效和無效 manifest 在兩個入口的結果。

## Acceptance

缺少 manifest 時依舊檔名選取外掛；有效 manifest 優先；無效 manifest 回報帶路徑的錯誤。目錄優先順序及既有入口驗證保持一致。

## Verification

- 核對兩條外掛路徑，執行離線 Go compile、聚焦回歸與獨立靜態複核。
- Planner 核准 `python -B scripts/test.py ./internal/plugin -run '^TestOptionalPluginManifest$' -count=1`，對應 `discover.go` `7a2f349`、`manifest.go` `ee928bd`、`manifest_test.go` `373f054`。已閱讀腳本與測試，採用工作區 Go 快取和測試暫存目錄，測試只寫入自己的夾具，外掛只解析路徑、不執行。
- 初次執行因測試夾具迴圈缺少括號，在測試編譯時停止。補齊括號後，Planner 核准同一命令重跑一次，測試檔版本 `35bf31a`，外掛程式版本沿用上列。
- 重跑通過，涵蓋缺少、有效及格式錯誤的 manifest，並同時核對查找與清單。`GOPROXY=off`、`GOSUMDB=off` 下的 `python -B scripts/compile.py` 通過，範圍內的 `git diff --check` 通過。
- 獨立靜態複核未發現搜尋順序、回退、manifest 驗證或套件路徑檢查回歸。檔案檢查與讀取原先各自回報錯誤，現在讀取失敗仍包含 manifest 路徑及原始錯誤。未執行全套測試或成品打包。

## TODO

實作與檢查已完成，變更留在目前工作區。

## Sources

- Issue: none

- [外掛 manifest 規格](../../../openspec/specs/cli-and-plugins/spec.md)

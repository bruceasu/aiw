# FD-129: Align shell completion with FD commands

**Status:** In Progress
**Revision:** 1  
**Priority:** Medium
**Review policy:** Self
**Evidence policy:** Markdown

## Problem

四種 shell 補全仍提示已移除的頂層 `wt`，現行 `git wt` 缺少補全；FD 子命令及 Fish 的結案選項也有缺漏。模板重複整理相同命令清單，部分 shell 在不需要 FD ID 時仍掃描資料夾。

## Solution

共用補全資料與模板替換，修正四種 shell 的命令位置。只在需要時讀取 FD ID，沿用現有搜尋位置與命令執行方式。

## Scope

PowerShell、Bash、Zsh、Fish 的補全生成器、現有命令參考及聚焦回歸。沿用現有命令介面，無全量外掛探索或安裝操作。

## Work items

- [x] 1.1 修正 `git wt`、`fd`、FD ID 及結案選項補全，合併共用資料整理。
- [x] 1.2 更新補全說明，驗證各模板生成正確的命令位置。

## Acceptance

根補全提示 `git`，`git wt` 下列出目前支援的八個命令。四種 shell 可補全 FD 子命令、適用的 FD ID 及 `fd close` 結果。根與命令層補全無需掃描 FD 資料夾。

## Verification

- 核對 Python CLI 與生成的命令路徑，執行離線 Go compile、指定的生成器回歸及獨立靜態複核。
- Planner 核准 `python -B scripts/test.py ./internal/commands/completion -run '^TestCompletionScripts$' -count=1`。已閱讀測試與腳本，測試只檢查記憶體中的模板文字，腳本使用工作區內的 Go 暫存及快取並關閉網路解析。對應 `completion.go` `0733b66`、`completion_test.go` `07bfc6a`。
- 初次生成器回歸通過。移除 Fish ID 擷取對群組輸出的依賴且加入斷言後，Planner 核准原命令重跑一次，對應 `completion.go` `f58ce9f`、`completion_test.go` `eb6e190`。
- 最終生成器回歸通過，涵蓋四種 shell 的輸出。`GOPROXY=off`、`GOSUMDB=off` 下執行 `python -B scripts/compile.py`，`aiw` 和 `aiw-req` 編譯通過。變更範圍的 `git diff --check` 通過。
- 獨立靜態複核比對 FD 與 `git wt` 解析器、四種補全位置及最後的 Fish ID 修正，未發現問題。沿用 Self，變更範圍是既有命令的候選項與補全位置。未載入各 shell 進行互動補全，也未安裝補全。

## TODO

實作與檢查已完成，變更留在目前工作區。

## Sources

- Issue: none

- [CLI 說明及補全規格](../../../openspec/specs/command-help-consistency/spec.md)

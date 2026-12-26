# FD-128: Simplify root CLI dispatch and FD help

**Status:** In Progress
**Revision:** 1  
**Priority:** Medium
**Review policy:** Self
**Evidence policy:** Markdown

## Problem

主 CLI 為兩個相容入口及一般外掛分別呼叫同一個分派函式，並重複轉交退出碼。根說明也把 FD 建立描述成一律要求 Planner。

## Solution

在同一段外掛分派處理相容入口及退出碼。清除主套件未使用的常數及參數檢查。讓根說明及命令參考列出現有的 FD 建立選項。

## Scope

主 CLI 分派、根說明及 FD 建立命令參考。保留命令名稱、參數、外掛查找、錯誤串流與退出碼。

## Work items

- [x] 1.1 合併外掛分派與退出碼處理，移除主程式的未使用定義。
- [x] 1.2 核對 FD 建立說明與 `aiw fd new --help` 的選項。

## Acceptance

內建命令仍優先於外掛。`issue` 仍傳給 `req`，`update` 仍傳給 `pkg update`。一般外掛錯誤仍顯示根說明，兩個相容入口維持原有錯誤處理。外掛退出碼原樣傳回。根說明列出 `--issue`、`--handoff`、`--worktree`。

## Verification

- 以 `GOPROXY=off` 和 `GOSUMDB=off` 執行 `python -B scripts/compile.py`，`aiw` 與 `aiw-req` 編譯通過。三份變更的 `git diff --check` 通過。
- 獨立靜態複核未發現分派、串流、參數及退出碼回歸。已採納說明建議，明確標注隔離僅適用於 Git，且 `--handoff` 可與 `--worktree` 併用。Self 適用於本次等效分派整理及既有選項補述。未執行測試或成品打包。

## TODO

實作與檢查已完成，變更留在目前工作區。

## Sources

- Issue: none

- [CLI 與外掛規格](../../../openspec/specs/cli-and-plugins/spec.md)
- [命令說明規格](../../../openspec/specs/command-help-consistency/spec.md)

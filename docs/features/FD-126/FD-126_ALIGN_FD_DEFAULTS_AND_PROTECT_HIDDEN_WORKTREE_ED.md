# FD-126: Align FD defaults and protect hidden worktree edits

**Status:** In Progress
**Revision:** 1  
**Priority:** Medium
**Review policy:** Self
**Evidence policy:** Markdown

## Problem

README 把隔離工作區及獨立審查描述為日常預設。FD worktree 使用 `git status` 判斷本機修改，索引旗標可能隱藏需要保護的檔案。

## Solution

讓 README 符合現行 FD 規格。讓兩套 worktree 命令共用現有的索引旗標檢查，並在 FD 交付及清理時納入結果。

## Scope

README、FD 使用指南、Git 外掛內部檢查及離線回歸。沿用既有 CLI 和交付方式。

## Work items

- [x] 1.1 說明目前工作區、自查及選用 worktree 的流程。
- [ ] 1.2 保護 FD 交付與清理時可能被索引旗標隱藏的檔案。

## Acceptance

重疊的父工作區檔案使交付在修改前停下。無關的父工作區檔案及索引旗標保留。FD 工作區有這類檔案時拒絕要求乾淨工作區的操作。

## Verification

- 核對兩套入口、交付前檢查及清理條件，對變更的 Python 檔案做記憶體編譯。
- Planner 已閱讀固定測試入口與暫存儲存庫操作，核准執行 `python -B -m unittest tests.test_fd107_parent_edits.ParentEditTests.test_hidden_parent_edit_blocks_overlapping_delivery tests.test_fd107_parent_edits.ParentEditTests.test_hidden_fd_edit_blocks_delivery_and_removal tests.test_fd107_parent_edits.ParentEditTests.test_delivery_excludes_staged_parent_content_and_preserves_staging`。測試停用 Git hooks 與全域設定，只在本機暫存目錄寫入。核准對應 `git-wt.py` `f2b43a0`、`_worktree_ops.py` `4e1b947`、`test_fd107_parent_edits.py` `16f707d`。
- 第一次執行在 Windows 預設暫存目錄建立 fixture 時遇到 `WinError 5`，測試本體未執行。允許將該次程序的 `TEMP`、`TMP` 和 `TMPDIR` 設為工作區的 `.ai/test-tmp/fd-126` 後執行同一命令一次。
- 改用工作區內暫存目錄後，仍在建立 fixture 時遇到 `WinError 5`。兩次執行均未到達 Git 操作和斷言。保留錯誤狀態，未再執行。
- `git diff --check` 通過。`python -B -c` 使用內建 `compile` 檢查兩個外掛檔案及一個測試檔案，均通過。靜態檢查已比對 FD 規格、共用函式的呼叫位置及 Git 交付前、重試清理和要求乾淨工作區的檢查順序。

## TODO

- 1.2 已實作並加入回歸案例，尚待可建立暫存 Git 儲存庫的環境驗證。

## Sources

- Issue: none

- [FD 工作流規格](../../../openspec/specs/fd-workflow/spec.md)

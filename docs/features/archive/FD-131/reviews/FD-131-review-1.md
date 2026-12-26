# FD-131 獨立複核

- 審查事件 `FD-131-000002-review-requested`
- Reviewer session `fd131-reviewer-combined`
- 比對基準 `2368ceb8ce03cbd4a21442c277a5c6be2452fd63` 與 FD-131 Revision 2 的工作區實作。FD-126 至 FD-130 排除於本次審查。
- 結果為需修改。

## Findings

1. 發佈清理仍有已移出的網關入口。`scripts/start-gateway.bat:3` 與 `scripts/stop-gateway.bat:3` 呼叫已不存在的 `aiw gw`。`src/plugins/aiw-ai/README.md:20` 也引導使用者以該命令啟動服務。這使外部 Gateway 操作指引無法照做。移除舊啟停腳本，並改用由使用者另外啟動的外部服務及其實際端點。
2. `scripts/package_definitions.py:98` 的 `exclude` 使用 `ctags` 的基礎檔名，但 `build.py:287` 以相對於來源根的完整路徑比對。Linux 的 `linux-amd64/ctags` 因此仍會進入共用發佈載荷，與已內置的二進位重複。以平台相對路徑排除二進位，保留來源封存、授權及通知。

## 核對與限制

- 查看 `git diff`、`git diff --check`、`git rev-parse HEAD`、`git hash-object`、`rg`、`Get-Content`、`Get-ChildItem` 及 `Test-Path` 的結果，核對搬移後原始碼、授權、主程式分派、封裝與設定回退。
- 與 FD 的已測指紋核對內置索引腳本、Go 執行入口、回歸案例及發佈設定。回歸案例以暫存根目錄跑內置 Python、索引和 SQLite，使用純 Python 模式。發佈檢查涵蓋集合與外掛清單，未產製套件，故無法捕捉第二項載荷錯誤。
- Reviewer 未執行測試、建置、真實模型呼叫或安裝。Ctags 執行、Say 的翻譯與快捷鍵，以及最終套件內容均未獨立實測。

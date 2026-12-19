# 模板安裝

此壓縮包保留模板來源結構。下表的目標路徑相對於使用模板的專案根目錄。

| 來源 | 安裝位置 |
|---|---|
| AGENTS.md | AGENTS.md |
| prompts/ | .agents/prompts/ |
| references/pull_request.md | .agents/pull_request.md（選用） |
| copilot-instructions.md | .github/copilot-instructions.md（選用） |
| 各語言的 AGENTS.md | 對應模組根目錄下的 AGENTS.md |

單一語言專案若只有根目錄，將語言專屬內容合併到根規則，保留核心載入路徑。
語言版 Copilot 文件可供合併參考。已有專案規則時請先比對，避免覆蓋。
go/ANGETS.md 為舊版相容檔，不需要安裝。images/ 為原始附件。

根規則列出三份必讀核心文件。context-loading.md 供維護路由時查閱。
所有語言均可直接新增、修改和執行本地測試，包括 Go。外部服務、共享資料變更及破壞性操作仍須授權。

# FD-124 修訂後獨立複核

**結論為通過。** 首輪兩項必須修正的問題均已處理。這次只複核工作項 1.6 和直接受影響的呼叫路徑，未發現新的阻塞問題。

審查會話 `fd124-reviewer-6f62ac9d`，來源事件 `FD-124-000004-implementation-ready`，接收時 FD 修訂號 4。基線 `5f5a4dd02467be39ddae738fda6b32e2cb9c2a3b`，修訂提交 `7299c382ba9f599038d157d68a4e30672a991594`。

## 首輪問題核對

1. `src/plugins/aiw-git/_worktree_ops.py` 的 `protected_paths` 讀取 `git ls-files -v -z` 的小寫與 `S` 標記，以 `lstat` 區分稀疏檢出中缺席的檔案。同步、交付與實際移除前都經過 `require_clean`。主工作區的 `check_overlap` 在 `read-tree` 前納入受保護路徑及其上下層關係，狀態查詢停用可選寫入，保留原來的索引旗標。
2. 四個入口派發前都由同一檔案的 `resolve_target` 比對分支、絕對路徑和解析連結後的路徑。命中多個工作樹會停止，唯一命中仍要由 `check_target` 核對登記目錄。操作指南 `docs/usage/aiw-git-worktrees.md` 和 `openspec/specs/cli-and-plugins/spec.md` 已同步這兩項行為。

## 證據與限制

已核對 `tests/test_generic_worktrees.py` 新增的三個用例及[實作記錄](../reports/FD-124-implementation.md)。兩種真實索引旗標下，測試要求拒絕刪除、合併與同步並保留目標內容和旗標。主工作區重疊用例另核對 HEAD、旗標、檔案內容和工作樹仍在。目錄連結用例模擬解析到另一工作樹，要求明確回報歧義。實作會話記錄 Windows 上 9 項通過，耗時 20.453 秒，兩個變更的 Python 檔案通過記憶體編譯。

本輪使用 `aiw fd show`、`aiw fd claim`、`git rev-parse`、`git diff`、`Get-Content` 和 `Select-String` 核對交接、提交、文件及實作，以 `aiw fd emit` 交回結果。未重跑測試或編譯，未建置、安裝、連網或寫入 Git。實體目錄連結、Linux 及自訂 Git hooks 未實測，後續跨平台驗證可優先覆蓋實體連結。

# FD-131: Separate standalone tools and embed AIW commands

**Status:** Complete
**Revision:** 5
**Priority:** Medium
**Review policy:** Independent
**Evidence policy:** Markdown

## Problem

AIW 的發佈仍引用已移出工作區的網關與代理。使用者要求分離轉換器與壓縮器，並由主程式直接提供翻譯與程式碼索引。

## Solution

將轉換器與壓縮器搬到指定獨立目錄並調整離線建置。移除對應 AIW 外掛。以 Go 直接分派 Say，將既有 Python 索引器與 Ctags 嵌入主程式。保留 `aiw-all` 集合名稱及其現存 AIW 成員，清理已分離項目。

## Scope

現有工作區、`D:/03_projects/md-converter`、`D:/03_projects/asu-packer`、相關建置、文件、規格與測試引用。保留使用者原有修改、已安裝資料與歷史 FD 證據。

## Work items

- [x] 1.1 獨立搬移 `md-converter` 和 `asu-packer`，移除 AIW 外掛。
- [x] 1.2 內置 `say` 及其資源。
- [x] 1.3 內置 `ai-gen-index` 和 `ai-code-index`，保留 Python、Ctags 與資料格式。
- [x] 1.4 清理發佈目標與活躍引用，完成送審前編譯及檢查。

## Acceptance

兩個獨立目錄均能離線編譯。三個內置命令可以由 `aiw` 直接分派，安裝發佈清單不再依賴已移出的程式。

## Verification

- 獨立複核涵蓋公開命令與發佈契約變更。計畫編譯 AIW 與兩個獨立 Go 程式，核對目錄、命令路由與套件成員。
- Planner 核准 `python -B scripts/test.py ./internal/commands/codeindex -run '^TestBundledIndexCommands$' -count=1`，對應 `command.go` `865ed48`、測試 `d947659`、索引器 `db4a619`、產生器 `b921b78`。測試啟用本機 Python、純 Python 符號解析與暫存家目錄，其索引及 SQLite 檔案僅寫入夾具。
- Planner 核准離線唯讀的發佈目錄檢查 `python -B -c "import build; from scripts.package_definitions import collection_members; assert build.expand('bin') == ['aiw']; assert build.expand('aiw-all') == ['aiw', 'plugins', 'skills', 'aiw-all']; assert collection_members('aiw-all') == collection_members('aiw-core'); assert not {'say','ai-gen-index','ai-code-index','file-convert','packer','gateway','http-openai-proxy'}.intersection(build.plugin_targets()); print('release targets and plugin inventory verified')"`，對應 `build.py` `0e58309`、`package_definitions.py` `ace0b28`。命令只讀建置目標、集合和插件檔名。
- 跨目錄搬移已執行並核對兩個目的地中的 `go.mod` 與來源已移出。`go -C D:/03_projects/md-converter build -mod=readonly -o NUL .` 與 `go -C D:/03_projects/asu-packer build -mod=readonly -o NUL .` 均通過，使用 AIW 工作區快取與離線環境。
- `python -B scripts/compile.py` 在關閉 Go 網路解析時通過。上述索引回歸測試實際啟動 Python 並生成本地索引和 SQLite；發佈目標與外掛清單檢查通過。Python 記憶體編譯和 `git diff --check` 通過。
- 未產製最終套件、安裝、啟動網關或呼叫翻譯服務。索引回歸使用純 Python 模式，未執行 Ctags。
- 第一輪複核要求移除仍呼叫舊 Gateway 入口的腳本及說明，並避免把內置的 Linux Ctags 重複打包。已移除兩個腳本，保留外部 Gateway 客戶端與其設定說明，套件資源排除兩個平台的二進位相對路徑。
- Planner 核准 `python -B -c "import build; from scripts.package_definitions import collection_members; root = build.SRC / 'internal/commands/codeindex/third_party/universal-ctags'; assets = {item[0].relative_to(root).as_posix() for item in build.tree_entries(root, 'third_party/universal-ctags', exclude={'linux-amd64/ctags', 'windows-amd64/ctags.exe'})}; assert 'ctags-ab95af1.tar.gz' in assets and 'linux-amd64/notices/COPYING' in assets and 'windows-amd64/license/COPYING' in assets; assert not {'linux-amd64/ctags','windows-amd64/ctags.exe'} & assets; assert build.expand('bin') == ['aiw']; assert build.expand('aiw-all') == ['aiw','plugins','skills','aiw-all']; assert collection_members('aiw-all') == collection_members('aiw-core'); print('release catalog and Ctags assets verified')"`。對應 `package_definitions.py` `52ed173`，命令只讀套件來源樹和建置定義。
- 上述檢查通過。兩個 Ctags 二進位均排除，來源封存及兩個平台的授權文件仍在清單中。`rg` 複查現用程式、腳本及文件查無 `aiw gw` 和已刪除程式路徑的引用。

## TODO

等待獨立 Reviewer 驗證。

## Sources

- Issue: none

- [套件規格](../../../openspec/specs/aiw-packages/spec.md)
- [CLI 和外掛規格](../../../openspec/specs/cli-and-plugins/spec.md)

**Completed:** 2026-12-26
**Disposition reason:** Independent review passed and local migration verified.

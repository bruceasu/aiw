# FD-122: Prefer bundled Ctags with automatic symbol fallback

**Status:** Complete
**Revision:** 5
**Priority:** Medium
**Review policy:** Independent
**Evidence policy:** Markdown

## Problem

使用者希望日常生成索引時自動取得 Ctags 的作用域和行號，並能在無法使用 Ctags 的環境繼續工作。

## Solution

預設及顯式 auto 優先使用 FD-121 內置的 Ctags。缺少可執行檔、平台或執行介面不相容時整批改用純 Python。Ctags 未支援個別檔案時只回退該檔案，成功處理但沒有符號的檔案仍採用 Ctags 的結果。明確指定 builtin 時直接使用純 Python。已有的 ctags 選項持續要求 Ctags，真實執行或資料錯誤應回報。

## Scope

生成器、透過 scan/update 呼叫生成器的入口、CLI 幫助及相關文件。沿用既有掃描範圍、符號格式、路由規則和已封裝的原生檔案。

## Work items

- [x] 1.1 實作自動選擇、整批與逐檔回退，維持明確模式語意。
- [x] 1.2 將選項接到會啟動生成器的日常指令，更新幫助及文件。
- [x] 1.3 核對呼叫及失敗路徑、進行編譯檢查、取得獨立審查。

## Acceptance

無參數與 auto 走同一路徑。支援與不支援的檔案可混用。空結果不應觸發第二次符號擷取。顯式 builtin 全程不探測或啟動 Ctags。真正的索引錯誤在寫出結果前回報。

## Verification

- 核對內置版本 main/entry.c 與 main/parse.c：已識別並完成解析的檔案會產生 inputFile 項目；不識別的語言跳過。生成器開啟該項目以區分空清單與未處理的檔案，並排除檔案標記本身。
- 自查生成器預設、明確 builtin、強制 ctags、混合輸入、執行檔缺失和不支援的平台。普通解析失敗會保留錯誤；自動模式遇一般失敗碼時，以相同設定參數加 --version 判別程式是否接受索引所需的介面。
- 追蹤開發插件、安裝版、scan 與 update 的生成器選擇及參數。產生器錯誤會中止該倉庫的匯入，單純匯入既有索引無需啟動後端。
- 使用 git diff 與內置源碼靜態核對，並以 python -B 的 compile() 成功編譯三個變更的 Python 入口；調整相容性查詢後亦已編譯最終生成器。本次未執行 CLI 樣本、測試、打包或安裝。FD-121 的樣本只涉及前一版。
- 公開預設及跨指令行為改動需要獨立審查。

- 首輪獨立審查請求縮小 README 對輸出錯誤的保證，詳見 [審查報告](reviews/FD-122-review-1.md)。

- Worker fd122-worker-74a639 已處理 FD-122-000003-changes-requested，將 README 的保證限定於讀取和解析 Ctags 輸出時，並與 main 的寫檔順序核對。

- 文件修訂在 2f36b73 通過獨立覆核。詳見 [覆核報告](reviews/FD-122-review-2.md)。

## TODO

工作項和獨立審查已完成，可以歸檔。

## Sources

- Issue: none
- FD-121、CLI 插件及幫助規格、內置 Universal Ctags 原始碼。

**Completed:** 2026-11-30
**Disposition reason:** Default Ctags selection and Python fallback independently reviewed.

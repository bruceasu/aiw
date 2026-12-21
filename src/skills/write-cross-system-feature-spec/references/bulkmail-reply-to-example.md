# Bulkmail Reply-To 使用者需求案例

## 初始需求

> 先調查 Bulkmail 嘅邏輯同現有介接，寫入 `docs/`。我想加 `Reply-To`，應該由建立任務開始傳，定係上傳 S3 前先加？

使用者後續確認，每批由操作員從 Create 的下拉清單選擇一個地址，Review 以唯讀文字顯示，按 Send 才提交。有選地址時，每位收件人的寄送列追加第五欄。未選則維持四欄。交付是可以給 Coding Agent 使用的軟體規格。

## 如何把問題查到可決定的位置

| 線索 | 查法 | 對規格的影響 |
| --- | --- | --- |
| 「從建立任務開始增加」 | 追前端進入 Create 時的 `create-bulk-id`，再追確認頁的 `/save-and-send`。前者只配發批次號，後者提交批次資料。 | Create 收集批次值，Send 傳 `replyTo`。配發批次號的 API 無需帶值。 |
| 「放 CSV」 | 追清單上傳、`gzipMailList()` 及退信處理器。匯入檔用來建立收件名單，`gzipMailList()` 另行產生提供給 BulkMailer 的寄送清單。 | 改寄送 CSV 的 `writeRecord()`。原有順序為 `from`、`to`、`subject`、`unsubscribeUrl`。第五欄只在已設定時輸出。 |
| 「Review 要唯讀」 | 看現有 Selection／Verification 元件與按鈕。使用本機元件和示例資料重現兩步，確認操作員原先在 Selection 編輯，Verification 用作送出前核對。 | 把選填下拉放在範本和名單上傳之間，只能選系統提供的地址。在 Review 顯示同一個將提交的值，按「上一步」保留選項。 |
| 歷史 Excel 規格 | 比對欄位表、請求範例及實作。舊 Excel 的寄送列只有三欄，目前 CRM 寫四欄。 | 以現行 CRM 程式確認四欄基準。取得實際 BulkMailer 的讀檔實作或整合測試前，第五欄的下游支援仍待驗證。 |

## 交接規格摘錄

1. 從下拉清單選填單一地址。前端提供選項，服務端在建立批次或產生副作用前確認所選地址仍在同一候選清單。以可空的批次欄位 `reply_to` 保存清單中的地址值，供產檔及日後追溯。候選清單的設定來源及實際地址是待確認事項。
2. 寄送清單依原流程用 CSV writer 產生、GZIP 壓縮及上傳 S3。未設定時每列恰好四欄。已設定時，每列保留原有四欄並追加同一個地址。以下兩列分別代表不同設定的批次。

   ```csv
   sender@example.com,recipient@example.com,"Service update, December",Do not create unsubscribe url.
   sender@example.com,recipient@example.com,"Service update, December",Do not create unsubscribe url.,replies@example.com
   ```

3. 規格列出讀給 Coding Agent 的實作入口。前端是建立抽屜與兩個步驟元件，後端是送出控制器、批次模型及 `BulkEmailSaveAndSendAction`。完整規格放於專案 `docs/`。
4. 驗收包括下拉選項、未帶欄位的舊請求、多收件人、清單外或已移除的地址、返回修改、新批次重設，以及主旨含逗號的 CSV。先以 CSV reader 檢查 GZIP 解壓後的欄數與值。端到端再以測試信的原始標頭確認第五欄實際成為 `Reply-To`，並驗證四欄批次仍可寄送。

## 下次可以沿用的判斷

- 遇到「在哪一步加欄位」，先區分資料何時被輸入、何時被確認、何時提交、何處實際生效。
- 遇到「放進檔案」，先找出正確的出站產物和讀取者，再定義欄位順序、空值及舊版相容。位置與空值規則由個別系統及需求決定。
- 遇到舊文件與程式不一致，保留兩邊證據及適用範圍，將尚未證實的下游行為轉成明確的整合驗收。

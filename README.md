# Pixnet Backup App

將痞客邦部落格的公開文章匯出為 Movable Type 格式。

## 安裝

需要 Python 3.15：

```powershell
python -m pip install -e ".[dev]"
```

## 執行

```powershell
pixnet-backup --start-url '你的部落格網址' --output-dir exports --checkpoint progress.json
```

常用參數：

- `--start-url`：指定部落格首頁。
- `--output-dir`：匯出檔案目錄。
- `--checkpoint`：成功文章 URL 的斷點檔案。
- `--limit`：限制此次最多匯出的文章數量，例如 `--limit 1`。
- `--min-delay`、`--max-delay`：文章請求間的隨機延遲秒數。
- `--log-level`：`DEBUG`、`INFO`、`WARNING` 或 `ERROR`。

輸出檔名為 `blog-export-mt-YYYYMMDDhhmmss.txt`，編碼為 UTF-8 無 BOM。

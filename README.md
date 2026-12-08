# Joymusic 教師管理系統（b2b.joymusic.online）

這個 repo 只負責發布：網站內容每 15 分鐘從練功坊正式站 `app.joymusic.online` 同步（`.github/workflows/sync.yml`），程式本身都在 `saxsavior-dojo`。
練功坊的 `assets/dojo.js` 看到網址是 `b2b.` 開頭時，就改載入 `assets/b2b.js`：只開教師管理系統；沒有教師身分的帳號看到「教師事業診斷・合作申請」問卷。

改了練功坊之後想馬上更新 b2b：到這個 repo 的 Actions →「從練功坊同步並發布」→ Run workflow。

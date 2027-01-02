# SoloCraft（索洛工藝）

類似 Bloxd 的網頁 3D 方塊遊戲，由小黑、原初之人與索羅維亞合作製作。

- 直接開啟 `SoloCraft.html` 即可遊玩（單檔、無外部依賴）。
- 目前版本 v0.7：程序生成世界、挖掘／放置、創造／生存模式、四種炸彈（圖形區隔）、掉落物與拾取、2×2 合成、工具分級、收集煤炭目標、手機觸控、無限地形（區塊生成）、本機存檔（formatVersion 4）。
- 多人模式開發中（房間碼＋伺服器權威設計）。

## 開發

- `game-template.html`：遊戲原始碼模板（`__ASSETS__` 為紋理注入點）
- `assets.json`：內嵌紋理 data URI
- `tools/build_assets.py`：正規化使用者紋理、生成同風格紋理、套用辨識修正
- `tools/build_game.py`：組裝 `SoloCraft.html`
- `tools/test_game.js`：headless 邏輯測試
- `docs/SPEC.md`、`docs/COLLABORATION.md`：規格與協作紀錄

紋理風格：9×9 邏輯像素、2–4 個平面色、無漸層無描邊、nearest-neighbor 放大。

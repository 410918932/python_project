# 素材來源與授權

| 用在哪裡 | 素材 | 來源 | 授權 |
|---|---|---|---|
| 3 星獎勵（寶石名稱） | Corpora 的 gemstones 清單（350 種寶石礦物英文名） | https://github.com/dariusk/corpora （檔案：data/materials/gemstones.json） | CC0 1.0（公眾領域貢獻，可自由使用、不需標註） |
| 5 星、4 星角色（名字、稱號、台詞） | 自己創作 | 本專題 | 自創 |
| 寶石中文名 | 自己翻譯 | 本專題 | 自創 |

## 說明

- Corpora 是 Darius Kazemi 整理的公開文字資料庫，專案說明寫明所有資料採用 CC0 授權：
  「Since Corpora is more data than code, I have chosen to CC0 license this (rather than MIT license or similar).」
  CC0 代表作者放棄著作權，任何人都能使用、修改，不需要標註。雖然不需要標註，這裡還是寫出來源，讓別人知道資料從哪來。
- 原始檔保留在 `data/source/corpora_gemstones.json`（下載日期：2026/12/16）。
- `tools/convert_gems.py` 負責把原始 JSON 整理成遊戲用的 `data/gems_3star.csv`：從 350 種裡挑出 25 種常見寶石，並加上中文名。

# 製作工具

玩遊戲不需要這個資料夾，改遊戲才會用到。

## 還原成工作資料夾

工具裡的路徑寫死在 `/home/claude/game` 和 `/home/claude/vo`，先跑：

```
sh dev/restore.sh
```

它會把遊戲本體放到 `/home/claude/game/src`，把 `a/*.json` 轉回工具要讀的 `.bin`，並把角色的聲音樣本轉回 wav。之後在 `/home/claude/game` 改，改完跑 `tools/dist.py` 產生 `dist/`，再把 `dist/` 的內容複製回這個庫的最外層。

需要：Python 3（numpy、Pillow、fonttools、playwright）、Node、ffmpeg、Google Chrome；重算場景另外要 `bpy`（Blender）。

## tools/　模型、場景、測試

| 檔案 | 用途 |
|---|---|
| `chars2.py`、`props2.py`、`sdf.py`、`sdf.c`、`bake.py` | 人物和道具的形狀與上色 |
| `rooms.py`、`rooms2.py`、`signs2.py`、`slip.py`、`roomexport2.py`、`mkjson.py` | 場景底圖與招牌 |
| `fonts.py` | 改過任何文字之後要跑，重新裁字型（在 `tools/` 裡面執行） |
| `dist.py` | 產生要上線的檔案，並檢查有沒有缺檔 |
| `t_full3.py` | 用模擬觸控從標題玩到結局 |
| `t_moves.py`、`t_two.py`、`t_ticket.py` | 五關手感的分解畫面、兩指同按 |
| `t_order.py` | 每關玩一遍，把畫面上的字照順序列出來，檢查劇情通不通 |
| `t_touch.py`、`t_real.py`、`t_end2.py`、`t_cover.py` | 摸錯人、被抓包、連續模式、有沒有台詞漏錄 |

## sim/　不開畫面的試玩

- `moves.mjs`：不同習慣的模擬玩家試五關手感，調難度用。
- `fair.mjs`：每種擺法是不是都拿得到。
- `clip.mjs`、`m4.mjs`：有沒有東西互相穿過。

## voice/　配音

| 檔案 | 用途 |
|---|---|
| `lines.py` | 全部台詞、誰說、怎麼說 |
| `news.json` | 報紙文字，改了 `js/news.js` 要重新匯出 |
| `gen.py`、`pyvox.py` | 錄音（VoxCPM2，模型要另外下載） |
| `score.py`、`final.py` | 用語音辨識檢查唸得對不對 |
| `mix.py`、`pick.json` | 挑選、調音量、打包成 `a/v_*.mp3` 和 `a/voice.json` |
| `cast/` | 每個角色的聲音樣本，錄新台詞時靠它維持同一個聲音 |

每句台詞的原始錄音太大，沒有放進來。`mix.py` 會從原始錄音重新打包，所以在新的電腦上加台詞時，不能只錄新的就直接跑它，否則舊台詞會不見；要先把 `lines.py` 全部重錄，或另外寫一段把新錄音接到現有的 `a/v_*.mp3` 後面。

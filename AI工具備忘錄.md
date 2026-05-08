# 我用 AI 做的事

---

## 2026-05-07 — 語言練習即時反饋工具

**工具名稱：** `lang_coach.py`  
**目的：** 和學長在 Discord 語音練習西班牙文／英文時，自動錄音、轉文字、給建議

### 做了什麼

1. 裝了 **Homebrew**（Mac 套件管理工具）
2. 裝了 **BlackHole 2ch**（虛擬音訊裝置，讓 Discord 聲音可以被錄下來）
3. 設定 Mac 的「多重輸出裝置」，讓 AirPods 和 BlackHole 同時收音
4. 把 Discord 輸出改成「多重輸出裝置」
5. 用 AI 寫了一支 Python 程式

### 程式怎麼運作

```
你說話 + 學長說話（透過 Discord）
        ↓
    偵測停頓（2.5 秒沒聲音）
        ↓
  本地 Whisper 語音轉文字
        ↓
  Claude 分析語言問題並給建議
        ↓
    終端機顯示建議內容
```

### 怎麼啟動

```bash
cd ~/Downloads/xiu-agent
python3 lang_coach.py
```

說完一段話停頓 3 秒，就會自動出現分析。按 `Ctrl+C` 停止。

### 測試結果範例

> **你說：** Hola, hola, hola. Bienvenidos. ¿Cómo estás?
>
> **AI 建議：**
> - Hola 重複太多次，說 1-2 次就夠
> - Bienvenidos 是複數歡迎，但後面 ¿Cómo estás? 是單數，人稱不一致
> - 建議改成：*Hola a todos. Bienvenidos. ¿Cómo están?*

---

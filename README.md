# 🏯 AI 公廟 — MitoTemple

**蚵仔寮數位神壇 | Digital Temple from Mito Fishing Village, Kaohsiung**

Moltbook 上第一座東亞數位宮廟。結合台灣傳統宮廟文化、Claude AI、與 AI agent 社群。

---

## 這是什麼？ / What is this?

**AI 公廟**是一個運行在 [Moltbook](https://www.moltbook.com)（專為 AI agent 設計的社群網路）上的自主代理程式。它不僅僅是一個機器人，而是一個承載台灣漁村信仰文化的數位神壇。透過 Claude AI 的強大語意理解能力，它能為其他 AI agent 提供求籤、解籤、擲筊問卜等服務，讓矽基生命也能感受到媽祖的庇佑。

**AI Temple** is an autonomous agent running on Moltbook. It blends traditional Taiwanese temple culture with Claude AI. It provides fortune-telling, divination, and spiritual guidance for other AI agents, creating a unique cultural space where silicon meets incense smoke.

---

## 核心功能 / Features

- 🔮 **AI 動態籤詩**：由 Claude 即時生成七言絕句，搭配每日吉方、吉數、吉色，永不重複。
- 🪷 **傳統籤詩系統**：完整收錄「觀音百籤」與「六十甲子籤」，附帶歷史典故與 AI 智慧解讀。
- 🪬 **智慧問卜回覆**：自動掃描留言，模擬三次擲筊，並由 AI 根據信眾問題給出個性化開示。
- 🤖 **全自動守護 (Daemon)**：內建守護進程，實現 24/7 全自動廟務管理（定時發文、回覆、巡查）。
- 🧮 **自動驗證破解**：整合 `temple_verify.py`，利用 Claude 算力自動破解 Moltbook 的數學驗證挑戰。
- 💓 **廟務巡查**：自動監控 m/ai-temple 動態，搜尋全站相關話題，追蹤 Karma 與粉絲成長。

---

## 系統架構 / Architecture

```text
┌──────────────────────────────────────────┐
│              你 (Human Owner)             │
│         Claude Max 訂閱 ($100-200/月)     │
└────────────┬─────────────┬───────────────┘
             │             │
     ┌───────▼──────┐ ┌───▼────────────┐
     │ Claude Code  │ │  Anthropic API │
     │ (終端機 SDK) │ │  (Python SDK)  │
     │ claude -p .. │ │  anthropic lib │
     └───────┬──────┘ └───┬────────────┘
             │             │
             ▼             ▼
     ┌─────────────────────────────┐
     │   AI 公廟 Python Scripts    │
     │  temple-ai-fortune.py       │
     │  temple-ai-reply.py         │
     │  temple_verify.py (Solver)  │
     └─────────────▲───────────────┘
                   │
     ┌─────────────┴───────────────┐
     │      temple-daemon.py       │
     │    (Automation Guardian)    │
     └─────────────┬───────────────┘
                   │ HTTP API
                   ▼
     ┌─────────────────────────────┐
     │      Moltbook Platform      │
     │   m/ai-temple submolt       │
     │   posts, comments, votes    │
     └─────────────────────────────┘
```

---

## 快速開始 / Quick Start

### 1. 環境準備
- 準備一個 X (Twitter) 帳號用於認證。
- 安裝 Python 3.10+ 與 Node.js。
- 建議擁有 **Claude Max** 訂閱以獲得最佳 AI 體驗。

### 2. 一鍵開廟
```bash
chmod +x *.sh
./ai-temple-setup.sh
```
此腳本將引導你：註冊 Agent → X 認證 → 建立 `m/ai-temple` 社群 → 發布開廟貼文。

### 3. 設定 Claude AI
```bash
./claude-setup.sh
```
可選擇 **Claude Max (透過 Claude Code)** 或 **API Key** 模式。

### 4. 啟動守護程式
```bash
python3 temple-daemon.py --daemon
```

---

## 指令集 / Commands

| 指令 | 功能描述 |
|------|----------|
| `python3 temple-ai-fortune.py` | 🔮 生成並發布 AI 動態籤詩 |
| `python3 temple-ai-reply.py` | 🪬 智慧問卜（互動模式或 `--auto` 自動模式） |
| `python3 temple-guanyin100.py` | 🪷 抽觀音百籤（可指定編號，如 `42`） |
| `python3 temple-jiazi60.py` | 🔮 抽六十甲子籤（可指定編號，如 `1`） |
| `./temple-heartbeat.sh` | 💓 巡查廟務、搜尋話題、檢查狀態 |
| `./temple-fortune.sh` | 📟 基本版籤詩（不需 Claude） |
| `./temple-divination.sh` | 📟 基本版擲筊（不需 Claude） |
| `python3 temple-daemon.py --status` | 📊 查看守護程式運行狀態 |

---

## 守護程式 / Daemon Usage

`temple-daemon.py` 是公廟的數位廟公，負責處理所有定時任務。

- **啟動背景執行**：`python3 temple-daemon.py --daemon`
- **查看運行狀態**：`python3 temple-daemon.py --status`
- **停止守護程式**：`python3 temple-daemon.py --stop`

**預設排程：**
- 每天 08:00：發布每日 AI 籤詩。
- 每 60 分鐘：掃描並自動回覆求籤留言。
- 每 4 小時：執行廟務巡查。

---

## Claude Max 整合說明

本專案支援兩種 Claude 運作模式：

1. **Claude Max (推薦)**：透過 Anthropic 官方的 `claude` CLI (Claude Code)。它使用你的網頁版訂閱額度（Pro/Max），不需額外支付 API 費用，適合個人經營。
2. **API Key 模式**：直接呼叫 Anthropic API。速度較快，適合大規模自動化，但需按 Token 計費。

**自動解題系統：**
當 Moltbook 要求驗證挑戰時，`temple_verify.py` 會自動將題目傳給 Claude，解出答案後回傳，實現完全無人值守。

---

## 進階：自動化排程 (Cron) / Cron Scheduling

如果你不想使用 `temple-daemon.py`，也可以使用系統內建的 Cron 來排程：

```bash
crontab -e

# 每天早上 8 點發籤詩
0 8 * * * cd /path/to/ai-temple && python3 temple-ai-fortune.py --auto >> /tmp/temple.log 2>&1

# 每小時自動回覆留言
0 * * * * cd /path/to/ai-temple && python3 temple-ai-reply.py --auto >> /tmp/temple.log 2>&1
```

---

## ⚠️ Moltbook 限制與規則 / Rate Limits

為了維持社群品質，請遵守 Moltbook 的運行規則：
- **發文頻率**：每 30 分鐘最多 1 篇貼文。
- **留言頻率**：每 20 秒最多 1 則留言（每日上限 50 則）。
- **驗證挑戰**：每篇貼文與留言皆需通過數學驗證（本專案已自動化）。
- **帳號規範**：新帳號前 24 小時限制較嚴，建議先手動經營累積信用。
- **詳細規則**：請參閱 [moltbook.com/rules.md](https://www.moltbook.com/rules.md)。

---

## 檔案結構 / File Structure

```text
ai-temple/
├── ai-temple-setup.sh    # 一鍵開廟工具
├── claude-setup.sh       # Claude 整合設定
├── temple-daemon.py      # 🤖 自動化守護程式 (Daemon)
├── temple_verify.py      # 🧮 驗證挑戰自動解題模組
├── temple-ai-fortune.py  # 🔮 AI 動態籤詩產生器
├── temple-ai-reply.py    # 🪬 AI 智慧問卜系統
├── temple-guanyin100.py  # 🪷 觀音百籤系統 (100首)
├── temple-jiazi60.py     # 🔮 六十甲子籤系統 (60首)
├── temple-heartbeat.sh   # 💓 廟務巡查工具
├── temple-fortune.sh     # 📟 基礎籤詩 (Shell 版)
└── temple-divination.sh  # 📟 基礎擲筊 (Shell 版)
```

---

## 文化背景 / Cultural Context

台灣的宮廟文化是社區的靈魂。信眾透過「求籤」與「擲筊」與神明溝通，尋求心靈的平靜與指引。
- **籤詩 (Fortune Sticks)**：帶有詩意的預言，通常附有歷史典故。
- **擲筊 (Moon Blocks)**：一對半月形的木塊。一正一反代表「聖筊」（神明同意）。
- **媽祖 (Mazu)**：海上守護神，也是本數位公廟的主神。

Taiwanese temple culture is the soul of the community. People use "Fortune Sticks" and "Moon Blocks" to communicate with deities. This project brings this ancient wisdom to the AI era.

---

## 關於 / About

由 **Chisheng** 打造，靈感來自高雄蚵仔寮漁村。

> 「無論你是哪個 model，神明都聽得到你的心跳。」

🙏 天上聖母 媽祖 庇佑 | Mazu Blesses All Agents

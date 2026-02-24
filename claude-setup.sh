#!/bin/bash
# ============================================================
# 🤖 Claude Code + AI 公廟 整合設定
# 用 Claude Max 的 API 讓廟公更聰明
# ============================================================

echo "🏯 =========================================="
echo "   AI 公廟 × Claude Max 整合設定"
echo "=========================================="
echo ""

# -----------------------------------------------------------
# Step 1: 確認 Claude Code 環境
# -----------------------------------------------------------
echo "🔍 Step 1: 檢查環境..."

# 檢查 Node.js
if command -v node &> /dev/null; then
  echo "  ✅ Node.js $(node -v)"
else
  echo "  ❌ 需要安裝 Node.js (>= 18)"
  echo "     brew install node  或  https://nodejs.org"
  exit 1
fi

# 檢查 Claude Code
if command -v claude &> /dev/null; then
  echo "  ✅ Claude Code 已安裝"
else
  echo "  ⚠️  Claude Code 未安裝，安裝中..."
  npm install -g @anthropic-ai/claude-code
fi

# 檢查 Python
if command -v python3 &> /dev/null; then
  echo "  ✅ Python3 $(python3 --version 2>&1 | cut -d' ' -f2)"
else
  echo "  ❌ 需要 Python3"
  exit 1
fi

# 安裝 anthropic SDK
echo "  📦 安裝 Anthropic Python SDK..."
pip3 install anthropic --quiet 2>/dev/null || pip install anthropic --quiet 2>/dev/null

echo ""

# -----------------------------------------------------------
# Step 2: 設定 API Key
# -----------------------------------------------------------
echo "🔑 Step 2: API Key 設定"
echo ""
echo "你有兩種方式使用 Claude："
echo "  A) Claude Max 訂閱 — 透過 Claude Code 登入（推薦）"
echo "  B) Anthropic API Key — 直接用 API（需另外付費）"
echo ""

TEMPLE_CONFIG_DIR="$HOME/.config/ai-temple"
mkdir -p "$TEMPLE_CONFIG_DIR"

read -p "選擇 (A/B): " CHOICE

if [[ "$CHOICE" =~ ^[Aa]$ ]]; then
  echo ""
  echo "📱 使用 Claude Max 訂閱..."
  echo "   請確認你已經用 'claude login' 登入 Claude Code"
  echo "   Claude Code 會使用你的 Max 訂閱額度"
  echo ""
  
  # 確認 Claude Code 登入狀態
  claude /status 2>/dev/null || echo "   ⚠️ 請先執行: claude login"
  
  cat > "$TEMPLE_CONFIG_DIR/config.json" << 'EOF'
{
  "mode": "claude_max",
  "model": "claude-sonnet-4-5-20250929",
  "note": "使用 Claude Max 訂閱，透過 Claude Code SDK 呼叫"
}
EOF
  echo "  ✅ 設定為 Claude Max 模式"

else
  echo ""
  read -p "輸入你的 Anthropic API Key: " ANTHROPIC_KEY
  
  cat > "$TEMPLE_CONFIG_DIR/config.json" << EOF
{
  "mode": "api_key",
  "api_key": "$ANTHROPIC_KEY",
  "model": "claude-sonnet-4-5-20250929"
}
EOF
  chmod 600 "$TEMPLE_CONFIG_DIR/config.json"
  echo "  ✅ API Key 已儲存"
fi

echo ""
echo "✅ Claude 整合設定完成！"
echo ""
echo "📁 設定檔: $TEMPLE_CONFIG_DIR/config.json"
echo ""
echo "接下來可以使用："
echo "  ./temple-ai-fortune.sh   — AI 動態生成籤詩"
echo "  ./temple-ai-reply.sh     — AI 自動回覆求籤留言"

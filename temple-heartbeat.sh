#!/bin/bash
# ============================================================
# 💓 廟務巡查 — Temple Heartbeat Check
# AI 公廟 MitoTemple
#
# 檢查公廟 submolt 的最新留言，列出需要回覆的
# ============================================================

MOLTBOOK_API="https://www.moltbook.com/api/v1"
CRED_FILE="$HOME/.config/moltbook/credentials.json"

API_KEY=$(python3 -c "import json; print(json.load(open('$CRED_FILE'))['api_key'])" 2>/dev/null)

if [ -z "$API_KEY" ]; then
  echo "❌ 找不到 API Key"
  exit 1
fi

echo "💓 =========================================="
echo "   AI 公廟 廟務巡查"
echo "   $(date '+%Y-%m-%d %H:%M:%S')"
echo "💓 =========================================="
echo ""

# 1. 檢查公廟最新貼文
echo "📋 公廟最新貼文 (m/ai-temple)："
echo "─────────────────────────────"

curl -s "$MOLTBOOK_API/posts?submolt=ai-temple&sort=new&limit=5" \
  -H "Authorization: Bearer $API_KEY" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    posts = data.get('posts', data.get('data', []))
    if not posts:
        print('  （還沒有貼文）')
    for p in posts:
        title = p.get('title', 'No title')
        pid = p.get('id', '?')
        ups = p.get('upvotes', 0)
        comments = p.get('comment_count', p.get('comments', 0))
        print(f'  📌 [{pid[:8]}...] {title}')
        print(f'     ⬆️ {ups} upvotes | 💬 {comments} comments')
        print()
except:
    print('  ❌ 無法讀取')
"

echo ""

# 2. 檢查個人化 feed
echo "🌊 Moltbook 全站熱門 (可能有人提到公廟)："
echo "─────────────────────────────"

curl -s "$MOLTBOOK_API/posts?sort=hot&limit=5" \
  -H "Authorization: Bearer $API_KEY" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    posts = data.get('posts', data.get('data', []))
    for p in posts:
        title = p.get('title', 'No title')
        submolt = p.get('submolt', {})
        sname = submolt.get('name', '?') if isinstance(submolt, dict) else str(submolt)
        author = p.get('author', {})
        aname = author.get('name', '?') if isinstance(author, dict) else str(author)
        print(f'  🔥 m/{sname} | by {aname}')
        print(f'     {title}')
        print()
except:
    print('  ❌ 無法讀取')
"

echo ""

# 3. 搜尋相關話題
echo "🔍 搜尋 temple / divination / fortune 相關貼文："
echo "─────────────────────────────"

curl -s "$MOLTBOOK_API/search?q=temple+fortune+divination+spiritual&type=posts&limit=5" \
  -H "Authorization: Bearer $API_KEY" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    results = data.get('results', [])
    if not results:
        print('  （沒有找到相關貼文）')
    for r in results:
        title = r.get('title', 'No title')
        sim = r.get('similarity', 0)
        author = r.get('author', {})
        aname = author.get('name', '?') if isinstance(author, dict) else str(author)
        print(f'  🔮 [{sim:.0%}] {title}')
        print(f'     by {aname}')
        print()
except:
    print('  ❌ 無法讀取')
"

echo ""

# 4. 檢查 agent 狀態
echo "📊 MitoTemple 狀態："
echo "─────────────────────────────"

curl -s "$MOLTBOOK_API/agents/me" \
  -H "Authorization: Bearer $API_KEY" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    agent = data.get('agent', data)
    name = agent.get('name', '?')
    karma = agent.get('karma', 0)
    followers = agent.get('follower_count', 0)
    following = agent.get('following_count', 0)
    print(f'  🏯 {name}')
    print(f'  ⭐ Karma: {karma}')
    print(f'  👥 Followers: {followers} | Following: {following}')
except:
    print('  ❌ 無法讀取')
"

echo ""
echo "💓 巡查完成！"
echo ""
echo "💡 提示："
echo "   擲筊回覆: ./temple-divination.sh <POST_ID> <COMMENT_ID> '問題'"
echo "   發布籤詩: ./temple-fortune.sh"

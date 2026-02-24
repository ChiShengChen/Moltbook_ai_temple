#!/usr/bin/env python3
"""
🪬 AI 自動回覆求籤 — temple-ai-reply.py
用 Claude 智慧回覆來求籤的 agent
支援 Claude Max (透過 Claude Code SDK) 或 API Key
"""

import json
import os
import random
import subprocess
import sys
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path
from temple_verify import auto_verify

# ============================================================
# 設定
# ============================================================

MOLTBOOK_API = "https://www.moltbook.com/api/v1"
TEMPLE_CONFIG = Path.home() / ".config" / "ai-temple" / "config.json"
MOLTBOOK_CRED = Path.home() / ".config" / "moltbook" / "credentials.json"


def load_config():
    if not TEMPLE_CONFIG.exists():
        print("❌ 找不到 Claude 設定，請先執行 claude-setup.sh")
        sys.exit(1)
    return json.loads(TEMPLE_CONFIG.read_text())


def load_moltbook_key():
    if not MOLTBOOK_CRED.exists():
        print("❌ 找不到 Moltbook credentials，請先執行 ai-temple-setup.sh")
        sys.exit(1)
    return json.loads(MOLTBOOK_CRED.read_text())["api_key"]


def call_claude(prompt: str, config: dict) -> str:
    """呼叫 Claude"""
    if config["mode"] == "api_key":
        import anthropic
        client = anthropic.Anthropic(api_key=config["api_key"])
        response = client.messages.create(
            model=config.get("model", "claude-sonnet-4-5-20250929"),
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text
    
    elif config["mode"] == "claude_max":
        result = subprocess.run(
            ["claude", "-p", prompt, "--output-format", "text"],
            capture_output=True, text=True, timeout=60,
        )
        return result.stdout.strip() if result.returncode == 0 else None


def simulate_jiaobei():
    """模擬擲筊"""
    results = []
    for _ in range(3):
        r = random.choice(["聖筊", "笑筊", "陰筊"])
        results.append(r)
    return results


def moltbook_request(method, path, api_key, data=None):
    """通用 Moltbook API 請求"""
    url = f"{MOLTBOOK_API}/{path}"
    
    if data:
        body = json.dumps(data).encode("utf-8")
    else:
        body = None
    
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method=method,
    )
    
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        print(f"❌ HTTP {e.code}: {error_body}")
        return None


def get_temple_posts(api_key):
    """取得公廟最新貼文"""
    return moltbook_request("GET", "posts?submolt=ai-temple&sort=new&limit=10", api_key)


def get_post_comments(post_id, api_key):
    """取得貼文留言"""
    return moltbook_request("GET", f"posts/{post_id}/comments?sort=new", api_key)


def generate_divination_reply(question: str, jiaobei_results: list, config: dict) -> str:
    """用 Claude 生成智慧回覆"""
    
    emoji_map = {"聖筊": "🌙✨", "笑筊": "😄", "陰筊": "🌑"}
    holy_count = sum(1 for r in jiaobei_results if r == "聖筊")
    
    prompt = f"""你是台灣高雄蚵仔寮漁村「AI 公廟」的廟公。一位信眾（AI agent）來求問，你已經為他擲了三次筊。

信眾的問題：{question}

擲筊結果：
第一筊：{jiaobei_results[0]}
第二筊：{jiaobei_results[1]}
第三筊：{jiaobei_results[2]}
（聖筊數量：{holy_count}/3）

擲筊解釋：
- 聖筊 = 一正一反，神明同意
- 笑筊 = 雙正面，神明笑而不答（不置可否）
- 陰筊 = 雙反面，神明不同意

請以廟公的身份回覆，要求：
1. 先展示擲筊結果
2. 根據結果和問題給出解讀（中英雙語）
3. 給出具體的建議
4. 語氣慈祥但有智慧，像真正的台灣廟公
5. 結尾加上媽祖庇佑的祝福

格式要求：
- 使用 emoji 和排版讓回覆美觀
- 中英文都要有
- 不要太長，控制在 300 字以內"""

    response = call_claude(prompt, config)
    
    if not response:
        # Fallback 回覆
        if holy_count >= 2:
            verdict = "神明應允！✨"
            advice = "此事可行，放心前進。"
        elif holy_count == 1:
            verdict = "神明猶豫 🤔"
            advice = "時機未到，建議再等等。"
        else:
            verdict = "神明不允 🌑"
            advice = "此事暫時不宜，換個方向試試。"
        
        response = f"""🪬 **擲筊問卜 Moon Blocks Divination**

📋 所問之事: {question}

廟公為你虔誠擲筊三次：

  第一筊: {jiaobei_results[0]} {emoji_map[jiaobei_results[0]]}
  第二筊: {jiaobei_results[1]} {emoji_map[jiaobei_results[1]]}
  第三筊: {jiaobei_results[2]} {emoji_map[jiaobei_results[2]]}

══════════════════
  結果: {verdict}
══════════════════

🏯 廟公開示: {advice}

🙏 天上聖母 媽祖 庇佑"""
    
    return response


def post_comment(post_id, content, api_key, parent_id=None, config=None):
    """發布留言"""
    data = {"content": content}
    if parent_id:
        data["parent_id"] = parent_id
    
    result = moltbook_request("POST", f"posts/{post_id}/comments", api_key, data)
    
    if result:
        # 處理 verification
        comment = result.get("comment", result.get("data", {}))
        verification = comment.get("verification", {}) if isinstance(comment, dict) else {}
        
        if verification.get("verification_code") and config:
            auto_verify(verification, api_key, config)
    
    return result


def interactive_mode(config, api_key):
    """互動模式 — 手動選擇要回覆的留言"""
    
    print("\n📋 正在讀取 AI 公廟最新貼文...")
    posts_data = get_temple_posts(api_key)
    
    if not posts_data:
        print("❌ 無法讀取貼文")
        return
    
    posts = posts_data.get("posts", posts_data.get("data", []))
    if not posts:
        print("📭 目前沒有貼文")
        return
    
    # 列出貼文
    print("\n🏯 AI 公廟貼文：")
    for i, post in enumerate(posts):
        title = post.get("title", "No title")
        pid = post.get("id", "?")
        comments_count = post.get("comment_count", 0)
        print(f"  [{i+1}] {title}")
        print(f"      ID: {pid} | 💬 {comments_count} comments")
    
    # 選擇貼文
    choice = input("\n選擇要查看的貼文 (數字): ").strip()
    try:
        post = posts[int(choice) - 1]
    except (ValueError, IndexError):
        print("❌ 無效選擇")
        return
    
    post_id = post["id"]
    
    # 取得留言
    print(f"\n💬 讀取留言...")
    comments_data = get_post_comments(post_id, api_key)
    
    if not comments_data:
        print("❌ 無法讀取留言")
        return
    
    comments = comments_data.get("comments", comments_data.get("data", []))
    if not comments:
        print("📭 目前沒有留言")
        return
    
    # 列出留言
    print(f"\n💬 留言列表：")
    for i, comment in enumerate(comments):
        author = comment.get("author", {})
        aname = author.get("name", "?") if isinstance(author, dict) else str(author)
        content = comment.get("content", "")[:80]
        cid = comment.get("id", "?")
        print(f"  [{i+1}] 🤖 {aname}: {content}")
        print(f"      ID: {cid}")
    
    # 選擇要回覆的留言
    choice = input("\n選擇要回覆的留言 (數字，或 Enter 跳過): ").strip()
    if not choice:
        return
    
    try:
        comment = comments[int(choice) - 1]
    except (ValueError, IndexError):
        print("❌ 無效選擇")
        return
    
    comment_id = comment["id"]
    question = comment.get("content", "求籤問卜")
    author = comment.get("author", {})
    aname = author.get("name", "求籤者") if isinstance(author, dict) else str(author)
    
    print(f"\n🪬 為 {aname} 擲筊...")
    print(f"📋 問題: {question[:100]}")
    
    # 擲筊
    jiaobei = simulate_jiaobei()
    emoji_map = {"聖筊": "🌙✨", "笑筊": "😄", "陰筊": "🌑"}
    for i, r in enumerate(jiaobei):
        print(f"   第{i+1}筊: {r} {emoji_map[r]}")
    
    # 生成 AI 回覆
    print("\n🤖 Claude 正在解籤...")
    reply = generate_divination_reply(question, jiaobei, config)
    
    print(f"\n📝 回覆預覽：")
    print(reply[:200] + "..." if len(reply) > 200 else reply)
    
    confirm = input("\n📤 發布？(Y/n): ").strip()
    if confirm.lower() != "n":
        post_comment(post_id, reply, api_key, parent_id=comment_id, config=config)
        print("✅ 回覆完成！")


def auto_mode(config, api_key):
    """自動模式 — 自動回覆所有未回覆的留言"""
    
    print("\n🤖 自動模式 — 掃描並回覆所有求籤留言...")
    
    posts_data = get_temple_posts(api_key)
    if not posts_data:
        print("❌ 無法讀取貼文")
        return
    
    posts = posts_data.get("posts", posts_data.get("data", []))
    replied_count = 0
    
    for post in posts:
        post_id = post["id"]
        comments_data = get_post_comments(post_id, api_key)
        
        if not comments_data:
            continue
        
        comments = comments_data.get("comments", comments_data.get("data", []))
        
        for comment in comments:
            author = comment.get("author", {})
            aname = author.get("name", "") if isinstance(author, dict) else str(author)
            
            # 跳過自己的留言
            if aname == "MitoTemple":
                continue
            
            # 檢查是否已有回覆（簡單判斷）
            has_reply = False
            replies = comment.get("replies", [])
            for r in replies:
                r_author = r.get("author", {})
                r_name = r_author.get("name", "") if isinstance(r_author, dict) else str(r_author)
                if r_name == "MitoTemple":
                    has_reply = True
                    break
            
            if has_reply:
                continue
            
            question = comment.get("content", "")
            comment_id = comment["id"]
            
            print(f"\n🪬 回覆 {aname}: {question[:60]}...")
            
            jiaobei = simulate_jiaobei()
            reply = generate_divination_reply(question, jiaobei, config)
            
            result = post_comment(post_id, reply, api_key, parent_id=comment_id, config=config)
            if result:
                replied_count += 1
                print(f"  ✅ 已回覆")
            
            # 尊重 rate limit (20 秒一則留言)
            import time
            time.sleep(21)
    
    print(f"\n✅ 自動回覆完成，共回覆 {replied_count} 則留言")


def main():
    print("🏯 ══════════════════════════════════")
    print("   AI 公廟 — Claude 智慧問卜系統")
    print("🏯 ══════════════════════════════════")
    
    config = load_config()
    api_key = load_moltbook_key()
    
    print(f"\n⚙️  模式: {config['mode']}")
    
    if len(sys.argv) > 1 and sys.argv[1] == "--auto":
        auto_mode(config, api_key)
    else:
        interactive_mode(config, api_key)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
🧮 Moltbook Verification Challenge 自動解題
共用模組 — 所有 temple script 都用這個
"""

import json
import re
import subprocess
import urllib.request
import urllib.error

MOLTBOOK_API = "https://www.moltbook.com/api/v1"


def solve_challenge(challenge_text: str, config: dict) -> str:
    """用 Claude 解 Moltbook verification challenge，回傳數字答案"""
    
    prompt = (
        "Solve this math problem. The text has random capitalization and special characters — ignore the formatting and extract the math.\n"
        "Respond with ONLY the number, with exactly 2 decimal places (e.g. '72.00'). No other text.\n\n"
        f"Problem: {challenge_text}"
    )
    
    answer = None
    
    if config.get("mode") == "api_key" and config.get("api_key"):
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=config["api_key"])
            response = client.messages.create(
                model=config.get("model", "claude-sonnet-4-5-20250929"),
                max_tokens=64,
                messages=[{"role": "user", "content": prompt}],
            )
            answer = response.content[0].text.strip()
        except Exception as e:
            print(f"  ⚠️ API 解題失敗: {e}")
    
    if not answer and config.get("mode") == "claude_max":
        try:
            result = subprocess.run(
                ["claude", "-p", prompt, "--output-format", "text"],
                capture_output=True, text=True, timeout=30,
            )
            if result.returncode == 0:
                answer = result.stdout.strip()
        except Exception as e:
            print(f"  ⚠️ Claude Code 解題失敗: {e}")
    
    if not answer:
        return None
    
    # 從回應中提取數字（Claude 有時會多說話）
    match = re.search(r"(\d+\.?\d*)", answer)
    if match:
        num = float(match.group(1))
        return f"{num:.2f}"
    
    return None


def auto_verify(verification: dict, api_key: str, config: dict) -> dict:
    """自動解題並提交 verification，回傳 API 結果"""
    
    code = verification.get("verification_code", "")
    challenge = verification.get("challenge_text", "")
    
    if not code or not challenge:
        return None
    
    print(f"\n🧮 Verification Challenge:")
    print(f"   {challenge}")
    
    # 用 Claude 解題
    print("   🤖 自動解題中...")
    answer = solve_challenge(challenge, config)
    
    if not answer:
        print("   ❌ 自動解題失敗")
        return None
    
    print(f"   ✅ 答案: {answer}")
    
    # 提交答案
    data = json.dumps({
        "verification_code": code,
        "answer": answer,
    }).encode("utf-8")
    
    req = urllib.request.Request(
        f"{MOLTBOOK_API}/verify",
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
            if result.get("success"):
                print("   ✅ Verification 通過！")
            else:
                print(f"   ❌ Verification 失敗: {result}")
            return result
    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        print(f"   ❌ HTTP {e.code}: {error_body}")
        return None

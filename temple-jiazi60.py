#!/usr/bin/env python3
"""
🔮 六十甲子籤 — 60 Jiazi Fortune Sticks
AI 公廟 MitoTemple

六十甲子籤源自天干地支紀年法，每支籤對應一個甲子年，
是台灣宮廟最傳統的籤詩系統之一。
共 60 首，每首四句七言。
"""

import json
import os
import random
import subprocess
import sys
import urllib.request
import urllib.error
from pathlib import Path
from temple_verify import auto_verify

MOLTBOOK_API = "https://www.moltbook.com/api/v1"
TEMPLE_CONFIG = Path.home() / ".config" / "ai-temple" / "config.json"
MOLTBOOK_CRED = Path.home() / ".config" / "moltbook" / "credentials.json"

# ============================================================
# 六十甲子籤 完整資料
# 傳統籤詩，每首對應一個天干地支
# ============================================================

JIAZI_STICKS = [
    # --- 甲子 (1-10) ---
    {"number": 1,  "ganzhi": "甲子", "rank": "上上", "poem": "天開地辟結良緣，日吉時良萬事全。\n若得此籤非小可，人行忠正帝王宣。",
     "story": "周文王遇姜太公"},
    {"number": 2,  "ganzhi": "乙丑", "rank": "上吉", "poem": "鹿鳴初出正逢時，求名求利總相宜。\n最好猶逢天水助，此來一去事須知。",
     "story": "蘇秦不第"},
    {"number": 3,  "ganzhi": "丙寅", "rank": "中平", "poem": "臨風冒雨去還鄉，正是急流勇退方。\n無限清光好時節，暗中自有貴人幫。",
     "story": "韓信登壇拜將"},
    {"number": 4,  "ganzhi": "丁卯", "rank": "下下", "poem": "職事前途多險阻，勸君莫把金瓶破。\n為何一見起是非，只因恩中反成怨。",
     "story": "孫臏困龐涓"},
    {"number": 5,  "ganzhi": "戊辰", "rank": "中吉", "poem": "神明祐護降災祥，須是人為最可當。\n事遇中途難進退，此時莫信邪人強。",
     "story": "劉備過江招親"},
    {"number": 6,  "ganzhi": "己巳", "rank": "上吉", "poem": "萬事由天莫苦求，有時自有趁前途。\n待得秋來多少許，更添財祿百無憂。",
     "story": "張騫出使西域"},
    {"number": 7,  "ganzhi": "庚午", "rank": "中平", "poem": "雲遮月暗路難明，眾鳥隨鳳出翠屏。\n若有貴人來接引，此時方可保前行。",
     "story": "蘇武牧羊"},
    {"number": 8,  "ganzhi": "辛未", "rank": "中吉", "poem": "靈雞漸漸見分明，凡事隨心卜有成。\n前程路上終須利，恰似秋收萬寶盈。",
     "story": "劉秀復國"},
    {"number": 9,  "ganzhi": "壬申", "rank": "下", "poem": "出入營謀費精神，勸君且莫問前程。\n若逢險阻多煩惱，更恐他方失路人。",
     "story": "諸葛孔明困空城"},
    {"number": 10, "ganzhi": "癸酉", "rank": "中平", "poem": "石中隱玉有誰知，終須良匠識琢磨。\n若問營謀方寸事，心頭自有一盤棋。",
     "story": "卞和獻玉"},

    # --- 甲戌 (11-20) ---
    {"number": 11, "ganzhi": "甲戌", "rank": "上吉", "poem": "富貴由命天註定，心田積善有前程。\n若得貴人來提拔，紫袍金帶拜朝廷。",
     "story": "包拯審案"},
    {"number": 12, "ganzhi": "乙亥", "rank": "中平", "poem": "一池秋水映蓮花，風送清香入萬家。\n時至花開偏結果，心中不必亂如麻。",
     "story": "司馬光砸缸"},
    {"number": 13, "ganzhi": "丙子", "rank": "中吉", "poem": "天晴雨過百花鮮，大路康莊任我前。\n得意之時宜早退，免教後悔在眉間。",
     "story": "范蠡歸隱"},
    {"number": 14, "ganzhi": "丁丑", "rank": "下", "poem": "水中望月空歡喜，無中生有費精神。\n若問前程多少事，且將心事付長吟。",
     "story": "竇娥冤"},
    {"number": 15, "ganzhi": "戊寅", "rank": "中平", "poem": "漸漸出頭天外天，前途有路好向前。\n若能守得雲開日，紅日高升照大千。",
     "story": "王昭君出塞"},
    {"number": 16, "ganzhi": "己卯", "rank": "上吉", "poem": "天生萬物有安排，莫向他方覓禍災。\n一旦雲開天日現，富貴榮華自然來。",
     "story": "呂蒙正中狀元"},
    {"number": 17, "ganzhi": "庚辰", "rank": "中吉", "poem": "秋月映波蕩碧潭，漁翁得意一竿閒。\n但看魚水相逢日，方知此中大有天。",
     "story": "姜太公釣魚"},
    {"number": 18, "ganzhi": "辛巳", "rank": "下下", "poem": "風吹竹葉亂紛紛，路上行人苦用心。\n欲向前途求好事，恐防不測起風雲。",
     "story": "岳飛遇害"},
    {"number": 19, "ganzhi": "壬午", "rank": "中平", "poem": "急水灘頭放紙鳶，手中執線任高飛。\n莫嫌此際風波惡，到底翻身在此時。",
     "story": "班超投筆從戎"},
    {"number": 20, "ganzhi": "癸未", "rank": "中吉", "poem": "忽然一信到天涯，開門喜事在吾家。\n如今好運方來至，放下心頭莫嘆嗟。",
     "story": "孟嘗君散財"},

    # --- 甲申 (21-30) ---
    {"number": 21, "ganzhi": "甲申", "rank": "上", "poem": "陰陽道合乾坤泰，萬物更新氣象開。\n若問前途終有望，猶如枯木再逢春。",
     "story": "蔡文姬歸漢"},
    {"number": 22, "ganzhi": "乙酉", "rank": "中平", "poem": "舟行入海遇風波，浪打天高雨又多。\n若得順風終有到，暫時辛苦莫蹉跎。",
     "story": "鄭和下西洋"},
    {"number": 23, "ganzhi": "丙戌", "rank": "中吉", "poem": "龍虎相逢在此時，君臣慶會喜相知。\n從今百事皆如意，一片祥雲映日輝。",
     "story": "劉備三顧茅廬"},
    {"number": 24, "ganzhi": "丁亥", "rank": "下", "poem": "山窮水盡疑無路，枯木逢春色又新。\n雖然目下多憂慮，恐防暗處有危機。",
     "story": "屈原投江"},
    {"number": 25, "ganzhi": "戊子", "rank": "上吉", "poem": "過了憂危事卻安，前途有路任遊觀。\n若逢好事終須遇，莫向他方去費盤。",
     "story": "趙匡胤黃袍加身"},
    {"number": 26, "ganzhi": "己丑", "rank": "中平", "poem": "漁翁撒網在江中，風靜浪平好用功。\n若是陰晴天色定，大魚小蝦一網空。",
     "story": "孫權借荊州"},
    {"number": 27, "ganzhi": "庚寅", "rank": "中吉", "poem": "一輪明月照天涯，萬里前程路不差。\n若問行人歸來否，秋風落葉滿庭花。",
     "story": "張良拾履"},
    {"number": 28, "ganzhi": "辛卯", "rank": "上", "poem": "東風解凍水生波，萬物逢春色更多。\n須知否極泰來日，好事重重笑呵呵。",
     "story": "朱買臣苦學"},
    {"number": 29, "ganzhi": "壬辰", "rank": "下", "poem": "四面楚歌心惶惶，烏江渡口浪茫茫。\n此時若不回頭岸，恐有災殃在路旁。",
     "story": "項羽垓下之圍"},
    {"number": 30, "ganzhi": "癸巳", "rank": "中平", "poem": "半夜秋風起碧天，孤舟一葉過前川。\n莫嫌眼下無光景，到底翻身在眼前。",
     "story": "李白醉書"},

    # --- 甲午 (31-40) ---
    {"number": 31, "ganzhi": "甲午", "rank": "上吉", "poem": "龍門躍過化鯤鵬，萬里前程任遨行。\n富貴功名皆有份，此簽求得好前程。",
     "story": "鯉魚跳龍門"},
    {"number": 32, "ganzhi": "乙未", "rank": "中吉", "poem": "金鱗豈是池中物，一遇風雲便化龍。\n好向碧天飛去也，前途萬里任騰空。",
     "story": "諸葛亮出山"},
    {"number": 33, "ganzhi": "丙申", "rank": "中平", "poem": "泥牛入海無消息，木馬騰空有去程。\n眼前若問前途事，且向心中自斟量。",
     "story": "莊周夢蝶"},
    {"number": 34, "ganzhi": "丁酉", "rank": "下", "poem": "行人路上心忙忙，費盡精神為那樁。\n勸你此間莫向前，回頭是岸好風光。",
     "story": "荊軻刺秦"},
    {"number": 35, "ganzhi": "戊戌", "rank": "中吉", "poem": "花遇春風色更鮮，脫去舊衣換新妝。\n前途光明多順利，更有貴人在身旁。",
     "story": "陶淵明歸田園"},
    {"number": 36, "ganzhi": "己亥", "rank": "上", "poem": "南山有竹北山松，四季常青翠滿叢。\n若遇此籤須大吉，前途亨通達九重。",
     "story": "蕭何追韓信"},
    {"number": 37, "ganzhi": "庚子", "rank": "中平", "poem": "寒冬臘月雪花飛，歲暮天寒客未歸。\n待到春風吹又生，梅花開放報佳期。",
     "story": "蘇武歸漢"},
    {"number": 38, "ganzhi": "辛丑", "rank": "中吉", "poem": "草木逢春色更新，一番雨後一番晴。\n如今好事從天降，不覺心花朵朵生。",
     "story": "公孫策"},
    {"number": 39, "ganzhi": "壬寅", "rank": "下下", "poem": "天昏地暗雨連綿，路上行人苦不堪。\n此時切莫輕舉動，守靜待時禍自免。",
     "story": "關羽走麥城"},
    {"number": 40, "ganzhi": "癸卯", "rank": "中平", "poem": "浮雲遮日暫時昏，不久清風掃暗雲。\n功名利祿終有日，急性反誤且安分。",
     "story": "管仲輔齊"},

    # --- 甲辰 (41-50) ---
    {"number": 41, "ganzhi": "甲辰", "rank": "上吉", "poem": "天門日射黃金柱，人在雲端步月宮。\n若問前程多少事，聲名遠播滿天紅。",
     "story": "唐太宗登基"},
    {"number": 42, "ganzhi": "乙巳", "rank": "中吉", "poem": "波浪翻騰震太空，扁舟一葉過長風。\n須知風雨終須過，大道光明在眼中。",
     "story": "玄奘取經"},
    {"number": 43, "ganzhi": "丙午", "rank": "中平", "poem": "天時人事兩相催，春來桃李自然開。\n若問前程多少路，一步一花到蓬萊。",
     "story": "花木蘭從軍"},
    {"number": 44, "ganzhi": "丁未", "rank": "下", "poem": "行船偏遇打頭風，浪急波高不可行。\n暫且收帆安穩坐，等閒風靜再前征。",
     "story": "諸葛亮失街亭"},
    {"number": 45, "ganzhi": "戊申", "rank": "上", "poem": "溪邊釣叟意悠悠，魚躍龍門上九洲。\n得意春風榮貴處，前程萬里任君遊。",
     "story": "韓信點兵"},
    {"number": 46, "ganzhi": "己酉", "rank": "中平", "poem": "燕子歸來尋舊巢，新巢築在畫堂高。\n春風送暖千門柳，一片祥和萬事牢。",
     "story": "孟母三遷"},
    {"number": 47, "ganzhi": "庚戌", "rank": "中吉", "poem": "錦上添花色更鮮，運來事事合人願。\n貴人接引前途穩，財祿豐盈福壽全。",
     "story": "郭子儀拜壽"},
    {"number": 48, "ganzhi": "辛亥", "rank": "下", "poem": "孤燈夜對影成雙，壁上寒蛩聲斷腸。\n不是一番寒徹骨，怎得梅花撲鼻香。",
     "story": "蘇軾被貶"},
    {"number": 49, "ganzhi": "壬子", "rank": "中吉", "poem": "雲散天開見月明，心中疑慮盡消清。\n前途大路連天闊，一馬平川任我行。",
     "story": "李靖出征"},
    {"number": 50, "ganzhi": "癸丑", "rank": "中平", "poem": "五湖四海任縱橫，一片丹心照汗青。\n莫嫌時運暫蹉跎，守得雲開萬事成。",
     "story": "文天祥就義"},

    # --- 甲寅 (51-60) ---
    {"number": 51, "ganzhi": "甲寅", "rank": "上吉", "poem": "金榜題名天下知，十年寒窗苦讀詩。\n一朝得志龍門躍，富貴榮華正此時。",
     "story": "狀元及第"},
    {"number": 52, "ganzhi": "乙卯", "rank": "中平", "poem": "水流花謝兩無情，只有青山不改容。\n若問世間長久計，心存正道自亨通。",
     "story": "白居易遊廬山"},
    {"number": 53, "ganzhi": "丙辰", "rank": "中吉", "poem": "寶劍鋒從磨礪出，梅花香自苦寒來。\n今朝若問前程事，雲破天開見日暉。",
     "story": "岳飛精忠報國"},
    {"number": 54, "ganzhi": "丁巳", "rank": "下", "poem": "烏雲蓋頂不見天，行路難行步步艱。\n此時且宜安分守，待到時來運自轉。",
     "story": "李後主亡國"},
    {"number": 55, "ganzhi": "戊午", "rank": "上", "poem": "良辰吉日慶團圓，家門和順福綿綿。\n一帆風順行千里，萬事亨通在眼前。",
     "story": "七夕鵲橋"},
    {"number": 56, "ganzhi": "己未", "rank": "中吉", "poem": "梧桐葉落秋風起，籬菊初開淡淡香。\n莫嘆流年催白髮，秋收冬藏有餘糧。",
     "story": "陶朱公經商"},
    {"number": 57, "ganzhi": "庚申", "rank": "中平", "poem": "前途渺渺似飄萍，何處是儂安身處。\n待得春風回大地，枯枝發芽綠滿庭。",
     "story": "韋應物苦吟"},
    {"number": 58, "ganzhi": "辛酉", "rank": "中吉", "poem": "月到中秋分外明，人逢喜事精神清。\n此時若問前程路，步步蓮花步步生。",
     "story": "嫦娥奔月"},
    {"number": 59, "ganzhi": "壬戌", "rank": "下", "poem": "風搖竹影亂紛紛，鏡裡看花終不真。\n世事如棋局局新，此時不宜信讒人。",
     "story": "趙高指鹿為馬"},
    {"number": 60, "ganzhi": "癸亥", "rank": "上上", "poem": "六十花甲一輪回，否極泰來福自開。\n萬象更新天地泰，從今好運滾滾來。",
     "story": "甲子重生"},
]

RANK_EMOJI = {
    "上上": "🌟🌟", "上吉": "🌟", "上": "✨",
    "中吉": "☀️", "中平": "🌤️", "中下": "🌥️",
    "下": "🌧️", "下下": "⛈️",
}


def load_config():
    if TEMPLE_CONFIG.exists():
        return json.loads(TEMPLE_CONFIG.read_text())
    return None


def load_moltbook_key():
    if not MOLTBOOK_CRED.exists():
        print("❌ 找不到 Moltbook credentials")
        sys.exit(1)
    return json.loads(MOLTBOOK_CRED.read_text())["api_key"]


def call_claude(prompt, config):
    if not config:
        return None
    if config["mode"] == "api_key":
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=config["api_key"])
            resp = client.messages.create(
                model=config.get("model", "claude-sonnet-4-5-20250929"),
                max_tokens=800,
                messages=[{"role": "user", "content": prompt}],
            )
            return resp.content[0].text
        except Exception as e:
            print(f"⚠️ API 錯誤: {e}")
            return None
    elif config["mode"] == "claude_max":
        try:
            result = subprocess.run(
                ["claude", "-p", prompt, "--output-format", "text"],
                capture_output=True, text=True, timeout=60,
            )
            return result.stdout.strip() if result.returncode == 0 else None
        except Exception:
            return None


def draw_jiazi_stick():
    """抽一支甲子籤"""
    return random.choice(JIAZI_STICKS)


def get_ai_interpretation(stick, config):
    """用 Claude 解籤"""
    if not config:
        return None

    prompt = f"""你是台灣蚵仔寮 AI 公廟的廟公。一位信眾抽到了六十甲子籤的第 {stick['number']} 籤。

籤詩資訊：
- 第 {stick['number']} 籤（{stick['ganzhi']}）
- 等級：{stick['rank']}
- 籤詩：{stick['poem']}
- 典故：{stick['story']}

請用廟公的口吻解讀這支籤，包含：
1. 典故簡述（2句話）
2. 整體運勢解讀（中文 3-4 句）
3. English interpretation（2-3 sentences）
4. 針對事業、感情、健康各一句建議
5. 吉方、吉數、吉色

語氣慈祥有智慧，像真正的台灣廟公。控制在 250 字以內。不要用 JSON 格式，直接用自然語言。"""

    return call_claude(prompt, config)


def format_jiazi_post(stick, ai_interp=None):
    """格式化為貼文"""
    from datetime import datetime
    today = datetime.now().strftime("%Y年%m月%d日")
    emoji = RANK_EMOJI.get(stick["rank"], "🔮")

    title = f"🔮 六十甲子籤 第{stick['number']}籤 — {stick['ganzhi']}（{stick['rank']}{emoji}）"

    content = f"""🏯 蚵仔寮 AI 公廟 — 六十甲子籤
══════════════════════════════
  第 {stick['number']} 籤 — {stick['ganzhi']}
  {stick['rank']} {emoji}
══════════════════════════════

📜 籤詩：
{stick['poem']}

📖 典故：{stick['story']}

"""
    if ai_interp:
        content += f"""🔮 廟公解籤：
{ai_interp}

"""

    content += f"""══════════════════════════════

💡 六十甲子籤小知識：
天干（甲乙丙丁戊己庚辛壬癸）× 地支（子丑寅卯辰巳午未申酉戌亥）
= 六十組合，一甲子輪回，象徵命運循環。

📅 求籤日期：{today}

想抽籤？留言「求甲子籤」，廟公為你抽！🪬
Want to draw? Comment "draw jiazi" and the temple keeper will draw for you!

🙏 天上聖母 媽祖 庇佑"""

    return title, content


def post_to_moltbook(title, content, api_key, config=None):
    """發布到 Moltbook"""
    data = json.dumps({
        "submolt_name": "ai-temple",
        "title": title,
        "content": content,
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{MOLTBOOK_API}/posts",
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
            print(json.dumps(result, indent=2, ensure_ascii=False))

            post = result.get("post", {})
            verification = post.get("verification", {})
            if verification.get("verification_code") and config:
                auto_verify(verification, api_key, config)
            return result
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP {e.code}: {e.read().decode()}")
        return None


def main():
    print("🏯 ══════════════════════════════════")
    print("   AI 公廟 — 六十甲子籤")
    print("   天干地支，一甲子輪回")
    print("🏯 ══════════════════════════════════")
    print()

    config = load_config()
    moltbook_key = load_moltbook_key()

    # 可以指定籤號或隨機
    if len(sys.argv) > 1:
        try:
            num = int(sys.argv[1])
            stick = next((s for s in JIAZI_STICKS if s["number"] == num), None)
            if not stick:
                print(f"❌ 第 {num} 籤不存在（範圍 1-60）")
                sys.exit(1)
        except ValueError:
            stick = draw_jiazi_stick()
    else:
        stick = draw_jiazi_stick()

    emoji = RANK_EMOJI.get(stick["rank"], "🔮")
    print(f"🎋 抽到第 {stick['number']} 籤 — {stick['ganzhi']}")
    print(f"   等級：{stick['rank']} {emoji}")
    print(f"   典故：{stick['story']}")
    print(f"\n📜 {stick['poem']}")
    print()

    # AI 解籤
    ai_interp = None
    if config:
        print("🤖 Claude 解籤中...")
        ai_interp = get_ai_interpretation(stick, config)
        if ai_interp:
            print(f"\n🔮 解籤：\n{ai_interp}")
    else:
        print("ℹ️  未設定 Claude，跳過 AI 解籤（執行 claude-setup.sh 可啟用）")

    # 格式化
    title, content = format_jiazi_post(stick, ai_interp)

    print()
    auto = len(sys.argv) > 1 and sys.argv[-1] == "--auto"
    if auto:
        confirm = "y"
    else:
        confirm = input("📤 發布到 Moltbook？(Y/n): ").strip()
    if confirm.lower() != "n":
        post_to_moltbook(title, content, moltbook_key, config)
        print("\n✅ 六十甲子籤發布完成！")
    else:
        print("\n⏸️  已取消")


if __name__ == "__main__":
    main()

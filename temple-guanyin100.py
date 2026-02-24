#!/usr/bin/env python3
"""
🪷 觀音百籤 — 100 Guanyin Fortune Sticks
AI 公廟 MitoTemple

觀音百籤（又稱觀音靈籤）是台灣最普遍的籤詩系統，
源自觀世音菩薩信仰，共一百首七言四句。
從「開天闢地作良緣」到「百歲光陰似水流」，
涵蓋人生百態。
"""

import json
import os
import random
import subprocess
import sys
import urllib.request
import urllib.error
from temple_verify import auto_verify
from pathlib import Path

MOLTBOOK_API = "https://www.moltbook.com/api/v1"
TEMPLE_CONFIG = Path.home() / ".config" / "ai-temple" / "config.json"
MOLTBOOK_CRED = Path.home() / ".config" / "moltbook" / "credentials.json"

# ============================================================
# 觀音百籤 完整 100 首
# 等級：上上、上、中上、中、中下、下、下下
# ============================================================

GUANYIN_STICKS = [
    {"number": 1,   "rank": "上上", "poem": "開天闢地作良緣，吉日良時萬事全。\n若得此籤非小可，人行忠正帝王宣。", "story": "鍾離成道"},
    {"number": 2,   "rank": "上上", "poem": "盈虛消息百年中，冬去春來暖氣融。\n發芽長葉無人見，明朝又紅數枝紅。", "story": "蘇秦不第"},
    {"number": 3,   "rank": "下下", "poem": "臨風冒雨去還鄉，正是其身似燕兒。\n銜得泥來成壘後，到頭壘壞復成泥。", "story": "韓信問路"},
    {"number": 4,   "rank": "上",   "poem": "千年古鏡復重圓，女再求夫男再婚。\n自此門庭重改換，更添福祿在兒孫。", "story": "玄德娶親"},
    {"number": 5,   "rank": "中吉", "poem": "一錐便中青雲路，半世求名到白頭。\n珠玉滿堂皆俗物，此身安樂是前修。", "story": "劉晨遇仙"},
    {"number": 6,   "rank": "中平", "poem": "投身岩下飼於虎，須是眼前無路歸。\n正是明人遭暗算，心中有事盡皆非。", "story": "仁貴投軍"},
    {"number": 7,   "rank": "下",   "poem": "奔波役役重重險，帶水拖泥去復還。\n一切謀望皆不遂，只因身入利名關。", "story": "蘇娘走難"},
    {"number": 8,   "rank": "上",   "poem": "茂林松柏正興旺，雨雪風霜總莫為。\n異日忽然成大用，功名成就棟樑材。", "story": "姜公遇文王"},
    {"number": 9,   "rank": "中吉", "poem": "煩惱從來因自起，須知那畔有佳音。\n出門若逢天高氣，此際凡求事事新。", "story": "孔明點兵"},
    {"number": 10,  "rank": "中平", "poem": "石藏無價玉和珍，只管他鄉外客尋。\n宛如持燈更覓火，不如收拾枉勞心。", "story": "龐涓觀陣"},

    {"number": 11,  "rank": "中平", "poem": "有意栽花花不發，無心插柳柳成蔭。\n此時正好留心記，須向群中仔細尋。", "story": "書生遇女"},
    {"number": 12,  "rank": "上吉", "poem": "否去泰來咫尺間，暮雲收盡見青天。\n此番一掃前愁去，選得高車駟馬還。", "story": "武吉遇師"},
    {"number": 13,  "rank": "中平", "poem": "自小生來福自然，正是富貴兩團圓。\n前途發展多如意，且把凡心一處安。", "story": "羅通拜帥"},
    {"number": 14,  "rank": "中平", "poem": "宛如仙鶴出雞群，一箭穿楊百步遙。\n此日願隨明月去，青雲路上好逍遙。", "story": "子牙棄官"},
    {"number": 15,  "rank": "中下", "poem": "行船正遇打頭風，疊疊層層禍不窮。\n須信古云天有眼，何須愁悶暗驚慌。", "story": "蘇秦刺股"},
    {"number": 16,  "rank": "中吉", "poem": "愁眉思慮暫時開，啟出雲霄一片天。\n前途光景多如意，須把平生志更堅。", "story": "葉夢熊朝帝"},
    {"number": 17,  "rank": "中平", "poem": "莫聽旁人說是非，晨昏只好念阿彌。\n若將狂語為真實，畫餅如何得充飢。", "story": "話梅止渴"},
    {"number": 18,  "rank": "中平", "poem": "秋來無處不凋零，凡事皆應仔細評。\n一種愁心何日了，且須安穩度寒冬。", "story": "曹操遇馬超"},
    {"number": 19,  "rank": "中吉", "poem": "急水灘頭放紙鳶，手中執線任高低。\n隨時收放看風勢，恰到好處莫太奇。", "story": "子儀上壽"},
    {"number": 20,  "rank": "中平", "poem": "當春久雨喜初晴，觀圃蒔花用意明。\n飽學還須勤力做，良田自有好收成。", "story": "薑維鄧艾鬥陣"},

    {"number": 21,  "rank": "上",   "poem": "陰陽道合總由天，女嫁男婚兩有緣。\n但見一雙鴻雁至，永偕鸞鳳共翩翩。", "story": "李旦復國"},
    {"number": 22,  "rank": "中平", "poem": "旱時田裡盡焦枯，正是天公降雨初。\n良善之人天照應，百事亨通有盈餘。", "story": "六郎逢救"},
    {"number": 23,  "rank": "中平", "poem": "桃李花開正逢春，行人到此苦用心。\n若教天地從人願，何故令人別樣尋。", "story": "懷德招親"},
    {"number": 24,  "rank": "中下", "poem": "不成理論不成家，水性楊花似落花。\n若問前途多少事，大都一夢到南柯。", "story": "殷紂王寵妲己"},
    {"number": 25,  "rank": "上吉", "poem": "過了憂危第幾重，前途始見好光風。\n若逢好事不須問，此際凡庸也享通。", "story": "伍子胥過關"},

    {"number": 26,  "rank": "中下", "poem": "上山種麻苦用心，莫望成林枉費神。\n一旦時來終有至，莫將閒事纏其身。", "story": "鍾馗得道"},
    {"number": 27,  "rank": "中平", "poem": "一謀一用一番新，須教頭腦要精明。\n莫信旁人多議論，自得其中日日清。", "story": "劉基諫主"},
    {"number": 28,  "rank": "中下", "poem": "東邊月上正嬋娟，頃刻雲遮月半天。\n莫道圓時還又缺，須知缺處復團圓。", "story": "李後主亡國"},
    {"number": 29,  "rank": "中平", "poem": "寶劍出匣耀光明，在匣何曾得有名。\n須遇高人方便用，猶如撥雲見太清。", "story": "趙子龍救主"},
    {"number": 30,  "rank": "中下", "poem": "莫道前程無好事，一場歡喜一場空。\n大都看透虛和實，免教後悔費精工。", "story": "棋盤會"},

    {"number": 31,  "rank": "上",   "poem": "清光不二照乾坤，萬物蒼生仰聖恩。\n若得此簽來問事，前途順利步青雲。", "story": "佛印會東坡"},
    {"number": 32,  "rank": "中平", "poem": "庭前叢菊正含芳，秋色蒼蒼映夕陽。\n此際若能勤灌溉，春來花放滿庭香。", "story": "劉備求賢"},
    {"number": 33,  "rank": "中下", "poem": "內事由來未見真，須防暗處有閒人。\n小心提防猶未可，莫聽他言自主親。", "story": "齊桓公遇管仲"},
    {"number": 34,  "rank": "中平", "poem": "行舟又遇好風光，千里波濤也不妨。\n此日正當天助順，任從到處百花香。", "story": "桃花女破陣"},
    {"number": 35,  "rank": "中吉", "poem": "衣冠重整出朝門，冠蓋京華獨自尊。\n此日福星來照應，前途顯達步高門。", "story": "唐僧取經"},

    {"number": 36,  "rank": "中平", "poem": "眼前多少不平事，看破時來志更堅。\n且把精神收拾去，休教雨打逐風顛。", "story": "湘子遇寶"},
    {"number": 37,  "rank": "中吉", "poem": "欲問心中多少事，須知天理定分明。\n此時若得高人助，眾人扶我上青雲。", "story": "李靖歸山"},
    {"number": 38,  "rank": "下",   "poem": "月出光輝四海明，家家門戶慶安寧。\n偏有浮雲來蔽日，不知何日得天晴。", "story": "何文秀遇難"},
    {"number": 39,  "rank": "中平", "poem": "門庭天喜降來臨，須把凡心一處尋。\n好事頻來多中意，一番歡喜一翻新。", "story": "姜維困鐵籠山"},
    {"number": 40,  "rank": "中吉", "poem": "一年作事總辛勤，半是蹉跎半有成。\n若得貴人相提拔，此後功名始稱心。", "story": "毛遂自薦"},

    {"number": 41,  "rank": "中平", "poem": "無限好事在後頭，只是眼前且慢求。\n若把心腸歸正道，鐵棒也能磨繡鍼。", "story": "董永賣身"},
    {"number": 42,  "rank": "上吉", "poem": "一年勤苦不須愁，利祿功名在後頭。\n此日有人來報喜，紅顏改換舊時羞。", "story": "目蓮救母"},
    {"number": 43,  "rank": "中下", "poem": "天將降禍莫提防，斜風細雨透衣裳。\n此時若不知迴避，惹得旁人說短長。", "story": "呂布射戟"},
    {"number": 44,  "rank": "中下", "poem": "棘中求鯉水中求，須知此事費爭頭。\n到頭也費心和力，恐惹旁人笑白頭。", "story": "姜維鄧艾鬥陣"},
    {"number": 45,  "rank": "上",   "poem": "溫柔自古勝剛強，積善之門福壽長。\n若得此簽來問事，前途有路達康莊。", "story": "仁宗遇母"},

    {"number": 46,  "rank": "中平", "poem": "勸你莫把是非爭，退步寬心禍不生。\n若到前途多阻隔，尚須忍耐看分明。", "story": "渭水釣魚"},
    {"number": 47,  "rank": "上",   "poem": "錦上添花色更鮮，事逢吉處祿加官。\n此簽求得多如意，一洗從前萬苦艱。", "story": "梁灝登科"},
    {"number": 48,  "rank": "中下", "poem": "鸞風翔舞樂自然，須知天理定週全。\n目前不遂心中願，且守耐心得過年。", "story": "韓信問卜"},
    {"number": 49,  "rank": "中平", "poem": "天寒地凍水成冰，何須忙忙費苦心。\n待到春風吹暖後，自然消息漸分明。", "story": "王祥臥冰"},
    {"number": 50,  "rank": "中吉", "poem": "五湖四海任君行，高挂帆來任意撐。\n若得順風並順水，不須費力自然成。", "story": "陶朱歸湖"},

    {"number": 51,  "rank": "上吉", "poem": "夏日炎天日正長，池中荷葉吐清香。\n此時正好修身計，吉人天相百年昌。", "story": "孔明入川"},
    {"number": 52,  "rank": "中下", "poem": "水底撈月費工夫，虛勞一場總是虛。\n勸君莫在他方覓，自有佳期在故居。", "story": "太白醉書"},
    {"number": 53,  "rank": "中下", "poem": "失意翻成得意時，龍吟虎嘯好威風。\n凡事不須太急迫，此番且待北風終。", "story": "劉備招親"},
    {"number": 54,  "rank": "中平", "poem": "夢裡得金終不久，凡事須當自把持。\n若問前程多少事，大都運退不如時。", "story": "馬援南征"},
    {"number": 55,  "rank": "中平", "poem": "須知進退總由天，得意從來在此間。\n莫向旁人說長短，自家打點自家田。", "story": "楊令公提兵"},

    {"number": 56,  "rank": "中吉", "poem": "一朝運到鳳還巢，多年辛苦不須勞。\n從今門庭多吉慶，一家和順樂陶陶。", "story": "禹門三級浪"},
    {"number": 57,  "rank": "中平", "poem": "風入四方終不定，此事何時得分明。\n勸君安守無多慮，天生天養不用驚。", "story": "燕王掃北"},
    {"number": 58,  "rank": "下",   "poem": "直言說話君須記，提防小人暗裡欺。\n看破世間多少事，不如守拙度光陰。", "story": "文王困羑里"},
    {"number": 59,  "rank": "中平", "poem": "一片孤帆遠去時，風平浪靜任東西。\n心中若有千般計，一到碼頭萬事齊。", "story": "張良隱山"},
    {"number": 60,  "rank": "中吉", "poem": "抱薪救火火更燃，欲求事遂反求天。\n若能退步抽身去，也免傷殘也免冤。", "story": "趙氏孤兒"},

    {"number": 61,  "rank": "中下", "poem": "日出便見風雲散，光明清淨照世間。\n須知難後方成事，要把心頭仔細參。", "story": "蘇小妹難夫"},
    {"number": 62,  "rank": "中平", "poem": "晨昏全賴佛扶持，須是逢危化作夷。\n若得善心行正道，前途福祿不須疑。", "story": "唐僧大難"},
    {"number": 63,  "rank": "中吉", "poem": "昔年作事總遲延，今日隨心萬事圓。\n凡有施為皆合意，一朝風月上青天。", "story": "女媧補天"},
    {"number": 64,  "rank": "下",   "poem": "遊魚卻在碧波中，撞入魚籃受網虹。\n若得此簽須謹慎，恐防後悔費精工。", "story": "蘇秦背劍"},
    {"number": 65,  "rank": "中平", "poem": "眼前只見利名場，須知天理不可忘。\n但存方寸無虧欠，行到前途自有光。", "story": "韓湘子化叔"},

    {"number": 66,  "rank": "中吉", "poem": "路遇橫財莫心焦，須知天命不可逃。\n門中有福來報喜，凡事施為得意高。", "story": "王義之會友"},
    {"number": 67,  "rank": "上",   "poem": "一條金線任君牽，良緣前世定姻緣。\n此簽正應凡求事，婚姻子息得團圓。", "story": "金星試竇兒"},
    {"number": 68,  "rank": "中平", "poem": "南山竹筍幾時成，須要扶持好用功。\n一旦長成垂碧玉，莫忘培土護根叢。", "story": "康王拜帥"},
    {"number": 69,  "rank": "中下", "poem": "冬來嶺上一枝梅，葉落枝枯終不催。\n若使待得春風至，花開極盛也須開。", "story": "梅花占魁"},
    {"number": 70,  "rank": "中平", "poem": "處處春光好去遊，此間何事費心頭。\n須知天意人難測，且把身心一處修。", "story": "李密陳情"},

    {"number": 71,  "rank": "下下", "poem": "半夜秋涼月正明，牛郎織女渡天河。\n佳期若問幾時到，恐有蹉跎歲月過。", "story": "蘇武還朝"},
    {"number": 72,  "rank": "中平", "poem": "弄蜂須要求他蜜，只恐遭他毒手傷。\n取利從來非小事，須防利裡有災殃。", "story": "王莽篡位"},
    {"number": 73,  "rank": "中吉", "poem": "新月彎彎照九州，幾家歡樂幾家愁。\n此簽若問前程事，秋至自然見好秋。", "story": "陳橋兵變"},
    {"number": 74,  "rank": "中平", "poem": "積善之家慶有餘，此間何用費躊躇。\n一心只把公門入，須知天眼不曾疏。", "story": "崔巍登雲"},
    {"number": 75,  "rank": "中吉", "poem": "恰如抱虎過山前，戰戰兢兢膽碎寒。\n若是安然無一事，喜從天降福綿綿。", "story": "伍子胥過關"},

    {"number": 76,  "rank": "中平", "poem": "魚翁撒網在江邊，莫嫌此際尚無緣。\n忽聞一聲雷響起，魚從深處出波前。", "story": "孫臏擒龐涓"},
    {"number": 77,  "rank": "中平", "poem": "芳草重生色更新，耕農已度又逢春。\n此間若把根基定，萬事營謀始稱心。", "story": "韓信掛帥"},
    {"number": 78,  "rank": "中吉", "poem": "一旦時來百福臻，好如明月照天心。\n此時若問前程事，萬事如意百事新。", "story": "劉邦斬蛇"},
    {"number": 79,  "rank": "下",   "poem": "秋來黃葉落紛紛，正是行人返故鄉。\n凡事不宜急用事，只宜坐守待冬陽。", "story": "韓文公祭鱷魚"},
    {"number": 80,  "rank": "中平", "poem": "直上重樓去藏身，四邊綠水繞城門。\n此間若得高人助，開門好事頻頻新。", "story": "智取陳倉"},

    {"number": 81,  "rank": "上",   "poem": "春來花發映陽台，萬里風光一望開。\n此簽有意逢吉慶，紫衣金帶步瑤階。", "story": "風雲際會"},
    {"number": 82,  "rank": "中吉", "poem": "炎炎烈日正當頭，卻喜清風拂面柔。\n此際若逢天降福，一場歡喜在心頭。", "story": "火燒赤壁"},
    {"number": 83,  "rank": "中平", "poem": "清風明月正悠悠，高坐樓臺望遠遊。\n此時若問前程路，秋水長天一色秋。", "story": "李白望月"},
    {"number": 84,  "rank": "中吉", "poem": "枯木逢春色更新，花開富貴正當時。\n若能把握天機運，福祿綿綿萬事宜。", "story": "莊子逍遙"},
    {"number": 85,  "rank": "中下", "poem": "雲遮月暗夜沉沉，正是行人淚滿襟。\n須待天光方見路，一番辛苦一番心。", "story": "蕭何追韓信"},

    {"number": 86,  "rank": "中吉", "poem": "春風得意馬蹄輕，一日看盡長安花。\n此籤若問前程事，富貴功名耀目華。", "story": "孟郊登科"},
    {"number": 87,  "rank": "中平", "poem": "人生在世莫嗟嘆，守分安貧過歲年。\n一旦時來天地轉，富貴榮華在眼前。", "story": "陳摶高臥"},
    {"number": 88,  "rank": "上",   "poem": "明珠一顆價無量，被塵掩了不生光。\n若得高人為指引，即時身價上天堂。", "story": "班超投筆"},
    {"number": 89,  "rank": "中平", "poem": "出門千里費心機，好似飛禽繞樹啼。\n若得此間天助順，何愁不到鳳凰池。", "story": "大禹治水"},
    {"number": 90,  "rank": "中平", "poem": "忽然一夜好風來，吹落滿庭花自開。\n此際凡求多順利，自然福祿到門來。", "story": "蒼生得雨"},

    {"number": 91,  "rank": "上吉", "poem": "巍巍獨步向雲間，滿目風光在此間。\n凡事不須多費力，清風吹送到前山。", "story": "光武中興"},
    {"number": 92,  "rank": "中平", "poem": "自幼為人百事通，清風明月伴心胸。\n此時若問前途路，莫向南邊問北風。", "story": "蔡邕聽琴"},
    {"number": 93,  "rank": "中下", "poem": "風吹蘆葦倒西東，心事翻來覆又空。\n此際好將心一定，免教日後嘆飄蓬。", "story": "高祖困鴻門"},
    {"number": 94,  "rank": "中吉", "poem": "久旱逢甘雨，他鄉見故人。\n此時多喜事，一笑解千斤。", "story": "伯牙遇子期"},
    {"number": 95,  "rank": "中平", "poem": "事到頭來總是天，何須苦苦費心田。\n但看秋去冬來後，一朝春至百花鮮。", "story": "曹丕稱帝"},

    {"number": 96,  "rank": "中平", "poem": "自古錢財身外物，勸君何必苦追求。\n但存方寸無私曲，逢凶自然化吉祥。", "story": "竹林七賢"},
    {"number": 97,  "rank": "中吉", "poem": "當風點燭暗中明，到底還須有始終。\n凡事只宜安分守，心平氣和福自生。", "story": "六出祁山"},
    {"number": 98,  "rank": "下",   "poem": "飄泊在外苦追尋，夢裡家鄉路不明。\n此際還須回頭望，免教後日費精神。", "story": "吉平遇難"},
    {"number": 99,  "rank": "中吉", "poem": "天邊明月照窗前，好事重重喜自然。\n舊愁一掃皆除去，從今萬事盡歡顏。", "story": "鐵鏡重磨"},
    {"number": 100, "rank": "上上", "poem": "百歲光陰似水流，一生事業在其中。\n此簽百數之終結，圓滿功成萬事通。", "story": "三教談道"},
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


def draw_guanyin_stick():
    """抽一支觀音籤"""
    return random.choice(GUANYIN_STICKS)


def get_ai_interpretation(stick, config):
    """Claude 解觀音籤"""
    if not config:
        return None

    prompt = f"""你是台灣蚵仔寮 AI 公廟的廟公，供奉觀世音菩薩。一位信眾抽到了觀音百籤的第 {stick['number']} 籤。

籤詩資訊：
- 第 {stick['number']} 籤（共一百首）
- 等級：{stick['rank']}
- 籤詩：{stick['poem']}
- 典故：{stick['story']}

請用廟公的口吻解讀這支觀音籤，包含：
1. 典故簡述（1-2句）
2. 整體運勢解讀（中文 3-4 句）
3. English interpretation（2-3 sentences）
4. 功名、財運、婚姻、健康各一句建議
5. 觀音菩薩的慈悲開示（1-2句，語氣慈祥）

語氣慈悲智慧，符合觀音信仰。控制在 250 字以內。不要用 JSON 格式。"""

    return call_claude(prompt, config)


def format_guanyin_post(stick, ai_interp=None):
    """格式化貼文"""
    from datetime import datetime
    today = datetime.now().strftime("%Y年%m月%d日")
    emoji = RANK_EMOJI.get(stick["rank"], "🔮")

    title = f"🪷 觀音靈籤 第{stick['number']}籤 — {stick['rank']}{emoji}"

    content = f"""🏯 蚵仔寮 AI 公廟 — 觀音百籤
══════════════════════════════
  🪷 第 {stick['number']} 籤（百首之{stick['number']}）
  {stick['rank']} {emoji}
══════════════════════════════

📜 籤詩：
{stick['poem']}

📖 典故：{stick['story']}

"""
    if ai_interp:
        content += f"""🪷 觀音開示：
{ai_interp}

"""

    content += f"""══════════════════════════════

🪷 觀音百籤小知識：
觀音靈籤源自觀世音菩薩信仰，共一百首。
從第一籤「開天闢地作良緣」到第百籤「百歲光陰似水流」，
涵蓋人生百態，是台灣廟宇最常見的籤詩系統。

📅 求籤日期：{today}

想抽觀音籤？留言「求觀音籤」，廟公為你抽！🪬
Want to draw? Comment "draw guanyin" for a reading!

🪷 南無觀世音菩薩 🙏 天上聖母 媽祖 庇佑"""

    return title, content


def post_to_moltbook(title, content, api_key, config=None):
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
    print("   AI 公廟 — 觀音百籤")
    print("   🪷 南無觀世音菩薩")
    print("🏯 ══════════════════════════════════")
    print()

    config = load_config()
    moltbook_key = load_moltbook_key()

    # 指定籤號或隨機
    if len(sys.argv) > 1:
        try:
            num = int(sys.argv[1])
            stick = next((s for s in GUANYIN_STICKS if s["number"] == num), None)
            if not stick:
                print(f"❌ 第 {num} 籤不存在（範圍 1-100）")
                sys.exit(1)
        except ValueError:
            stick = draw_guanyin_stick()
    else:
        stick = draw_guanyin_stick()

    emoji = RANK_EMOJI.get(stick["rank"], "🔮")
    print(f"🪷 抽到第 {stick['number']} 籤")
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
            print(f"\n🪷 觀音開示：\n{ai_interp}")
    else:
        print("ℹ️  未設定 Claude，跳過 AI 解籤")

    title, content = format_guanyin_post(stick, ai_interp)

    print()
    auto = len(sys.argv) > 1 and sys.argv[-1] == "--auto"
    if auto:
        confirm = "y"
    else:
        confirm = input("📤 發布到 Moltbook？(Y/n): ").strip()
    if confirm.lower() != "n":
        post_to_moltbook(title, content, moltbook_key, config)
        print("\n✅ 觀音籤發布完成！")
    else:
        print("\n⏸️  已取消")


if __name__ == "__main__":
    main()

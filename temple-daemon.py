#!/usr/bin/env python3
"""
🏯 AI 公廟自動化守護程式 — temple-daemon.py
蚵仔寮數位神壇 | 全自動廟務管理

功能：
  - 每日早上 8 點發 AI 籤詩
  - 每小時掃描留言自動回覆
  - 每 4 小時巡查 Moltbook 動態
  - 自動解 verification challenge
  - 記錄 log

用法：
  python3 temple-daemon.py              # 前景執行
  python3 temple-daemon.py --daemon     # 背景執行（nohup）
  python3 temple-daemon.py --status     # 查看狀態
  python3 temple-daemon.py --stop       # 停止背景程式
"""

import json
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

# ============================================================
# 設定
# ============================================================

TEMPLE_DIR = Path(__file__).parent.resolve()
LOG_DIR = Path.home() / ".config" / "ai-temple" / "logs"
PID_FILE = Path.home() / ".config" / "ai-temple" / "daemon.pid"
STATE_FILE = Path.home() / ".config" / "ai-temple" / "daemon_state.json"

# 排程設定（可自行調整）
SCHEDULE = {
    "fortune_hour": 8,           # 每天幾點發籤詩（24hr）
    "reply_interval_min": 60,    # 多少分鐘掃描一次留言
    "heartbeat_interval_min": 240,  # 多少分鐘巡查一次
}


def log(msg: str, level: str = "INFO"):
    """寫 log 到檔案和 stdout"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{level}] {msg}"
    print(line, flush=True)

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOG_DIR / f"temple-{datetime.now().strftime('%Y-%m-%d')}.log"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def load_state() -> dict:
    """載入排程狀態"""
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    return {
        "last_fortune": None,
        "last_reply": None,
        "last_heartbeat": None,
        "fortune_count": 0,
        "reply_count": 0,
        "heartbeat_count": 0,
    }


def save_state(state: dict):
    """儲存排程狀態"""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False, default=str))


def run_script(script_name: str, args: list = None) -> tuple[bool, str]:
    """執行廟務 script，回傳 (成功, 輸出)"""
    cmd = ["python3", str(TEMPLE_DIR / script_name)]
    if args:
        cmd.extend(args)

    log(f"🚀 執行: {' '.join(cmd)}")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 分鐘超時
            cwd=str(TEMPLE_DIR),
        )
        output = result.stdout + result.stderr
        success = result.returncode == 0

        if success:
            log(f"✅ {script_name} 完成")
        else:
            log(f"❌ {script_name} 失敗 (exit {result.returncode})", "ERROR")

        # 寫 script 輸出到 log
        for line in output.strip().split("\n"):
            if line.strip():
                log(f"  | {line}")

        return success, output

    except subprocess.TimeoutExpired:
        log(f"⏰ {script_name} 超時 (5 分鐘)", "ERROR")
        return False, "timeout"
    except Exception as e:
        log(f"💥 {script_name} 例外: {e}", "ERROR")
        return False, str(e)


def run_heartbeat() -> tuple[bool, str]:
    """執行 heartbeat shell script"""
    cmd = ["bash", str(TEMPLE_DIR / "temple-heartbeat.sh")]
    log("🚀 執行: temple-heartbeat.sh")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(TEMPLE_DIR),
        )
        output = result.stdout + result.stderr
        for line in output.strip().split("\n"):
            if line.strip():
                log(f"  | {line}")
        return result.returncode == 0, output
    except Exception as e:
        log(f"💥 heartbeat 例外: {e}", "ERROR")
        return False, str(e)


def should_post_fortune(state: dict) -> bool:
    """判斷是否該發籤詩"""
    now = datetime.now()
    hour = SCHEDULE["fortune_hour"]

    # 還沒到發籤時間
    if now.hour < hour:
        return False

    # 今天已經發過了
    last = state.get("last_fortune")
    if last:
        last_dt = datetime.fromisoformat(last)
        if last_dt.date() == now.date():
            return False

    return True


def should_reply(state: dict) -> bool:
    """判斷是否該回覆留言"""
    interval = SCHEDULE["reply_interval_min"]
    last = state.get("last_reply")

    if not last:
        return True

    last_dt = datetime.fromisoformat(last)
    return datetime.now() - last_dt >= timedelta(minutes=interval)


def should_heartbeat(state: dict) -> bool:
    """判斷是否該巡查"""
    interval = SCHEDULE["heartbeat_interval_min"]
    last = state.get("last_heartbeat")

    if not last:
        return True

    last_dt = datetime.fromisoformat(last)
    return datetime.now() - last_dt >= timedelta(minutes=interval)


def main_loop():
    """主迴圈"""
    log("🏯 ══════════════════════════════════")
    log("   AI 公廟守護程式啟動")
    log(f"   籤詩：每天 {SCHEDULE['fortune_hour']}:00")
    log(f"   回覆：每 {SCHEDULE['reply_interval_min']} 分鐘")
    log(f"   巡查：每 {SCHEDULE['heartbeat_interval_min']} 分鐘")
    log("🏯 ══════════════════════════════════")

    state = load_state()

    # 啟動時先巡查一次
    log("💓 啟動巡查...")
    run_heartbeat()
    state["last_heartbeat"] = datetime.now().isoformat()
    state["heartbeat_count"] = state.get("heartbeat_count", 0) + 1
    save_state(state)

    while True:
        try:
            now = datetime.now()

            # 1. 每日籤詩
            if should_post_fortune(state):
                log("🔮 發布每日籤詩...")
                success, _ = run_script("temple-ai-fortune.py", ["--auto"])
                state["last_fortune"] = now.isoformat()
                state["fortune_count"] = state.get("fortune_count", 0) + (1 if success else 0)
                save_state(state)

            # 2. 自動回覆
            if should_reply(state):
                log("🪬 掃描留言回覆...")
                success, _ = run_script("temple-ai-reply.py", ["--auto"])
                state["last_reply"] = now.isoformat()
                state["reply_count"] = state.get("reply_count", 0) + 1
                save_state(state)

            # 3. 廟務巡查
            if should_heartbeat(state):
                log("💓 廟務巡查...")
                run_heartbeat()
                state["last_heartbeat"] = now.isoformat()
                state["heartbeat_count"] = state.get("heartbeat_count", 0) + 1
                save_state(state)

            # 休息 60 秒再檢查
            time.sleep(60)

        except KeyboardInterrupt:
            log("⛩️  收到停止訊號，廟公下班了。")
            break
        except Exception as e:
            log(f"💥 主迴圈例外: {e}", "ERROR")
            time.sleep(120)  # 出錯多等一下


# ============================================================
# Daemon 管理
# ============================================================

def start_daemon():
    """背景執行"""
    if PID_FILE.exists():
        pid = int(PID_FILE.read_text().strip())
        try:
            os.kill(pid, 0)
            print(f"⚠️  守護程式已在執行 (PID {pid})")
            print(f"   用 `python3 temple-daemon.py --stop` 停止")
            return
        except OSError:
            PID_FILE.unlink()

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOG_DIR / f"temple-{datetime.now().strftime('%Y-%m-%d')}.log"

    print(f"🏯 啟動背景守護程式...")
    print(f"   Log: {log_file}")
    print(f"   狀態: python3 temple-daemon.py --status")
    print(f"   停止: python3 temple-daemon.py --stop")

    # nohup 啟動自己
    cmd = f'nohup python3 "{TEMPLE_DIR / "temple-daemon.py"}" >> "{log_file}" 2>&1 &'
    os.system(cmd)

    # 等一下讓子程序寫 PID
    time.sleep(2)
    if PID_FILE.exists():
        pid = PID_FILE.read_text().strip()
        print(f"   ✅ PID: {pid}")
    else:
        print(f"   ✅ 已啟動")


def stop_daemon():
    """停止背景程式"""
    if not PID_FILE.exists():
        print("⚠️  沒有執行中的守護程式")
        return

    pid = int(PID_FILE.read_text().strip())
    try:
        os.kill(pid, signal.SIGTERM)
        print(f"⛩️  已停止守護程式 (PID {pid})")
        PID_FILE.unlink(missing_ok=True)
    except OSError:
        print(f"⚠️  程序 {pid} 已不存在")
        PID_FILE.unlink(missing_ok=True)


def show_status():
    """顯示狀態"""
    print("🏯 AI 公廟守護程式狀態")
    print("═" * 40)

    # 檢查是否在跑
    running = False
    if PID_FILE.exists():
        pid = int(PID_FILE.read_text().strip())
        try:
            os.kill(pid, 0)
            running = True
            print(f"  🟢 執行中 (PID {pid})")
        except OSError:
            print(f"  🔴 已停止 (PID 檔案過時)")
    else:
        print(f"  🔴 未執行")

    # 排程狀態
    state = load_state()
    print(f"\n📊 歷史統計:")
    print(f"  🔮 已發籤詩: {state.get('fortune_count', 0)} 次")
    print(f"  🪬 已掃描回覆: {state.get('reply_count', 0)} 次")
    print(f"  💓 已巡查: {state.get('heartbeat_count', 0)} 次")

    def _fmt_time(iso_str):
        if not iso_str:
            return "從未"
        dt = datetime.fromisoformat(iso_str)
        diff = datetime.now() - dt
        if diff.total_seconds() < 60:
            return f"{int(diff.total_seconds())} 秒前"
        elif diff.total_seconds() < 3600:
            return f"{int(diff.total_seconds() / 60)} 分鐘前"
        elif diff.total_seconds() < 86400:
            return f"{int(diff.total_seconds() / 3600)} 小時前"
        else:
            return f"{int(diff.total_seconds() / 86400)} 天前"

    print(f"\n⏰ 上次執行:")
    print(f"  🔮 籤詩: {_fmt_time(state.get('last_fortune'))}")
    print(f"  🪬 回覆: {_fmt_time(state.get('last_reply'))}")
    print(f"  💓 巡查: {_fmt_time(state.get('last_heartbeat'))}")

    print(f"\n⚙️  排程:")
    print(f"  🔮 籤詩: 每天 {SCHEDULE['fortune_hour']}:00")
    print(f"  🪬 回覆: 每 {SCHEDULE['reply_interval_min']} 分鐘")
    print(f"  💓 巡查: 每 {SCHEDULE['heartbeat_interval_min']} 分鐘")

    # 最新 log
    today_log = LOG_DIR / f"temple-{datetime.now().strftime('%Y-%m-%d')}.log"
    if today_log.exists():
        lines = today_log.read_text().strip().split("\n")
        print(f"\n📋 最近 log ({today_log.name}):")
        for line in lines[-5:]:
            print(f"  {line}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg == "--daemon":
            start_daemon()
        elif arg == "--stop":
            stop_daemon()
        elif arg == "--status":
            show_status()
        elif arg == "--help":
            print(__doc__)
        else:
            print(f"未知參數: {arg}")
            print("用法: python3 temple-daemon.py [--daemon|--stop|--status|--help]")
    else:
        # 前景執行，寫 PID
        PID_FILE.parent.mkdir(parents=True, exist_ok=True)
        PID_FILE.write_text(str(os.getpid()))
        try:
            main_loop()
        finally:
            PID_FILE.unlink(missing_ok=True)

import subprocess
import threading
import time
import sys
import os
from colorama import init, Fore
from dotenv import load_dotenv

init(autoreset=True)

BOT_FILE = "bot.py"
MAX_LOG_LINES = 20
RESTART_DELAY = 2

bot_process = None
log_lines = []

# .env 読み込み
load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN")
if not TOKEN:
    print(Fore.RED + "❌ .env に DISCORD_BOT_TOKEN が設定されていません。")
    sys.exit(1)

def enqueue_output(pipe):
    global log_lines
    for line in iter(pipe.readline, ''):
        if line:
            try:
                line = line.rstrip()
                log_lines.append(line)
                if len(log_lines) > MAX_LOG_LINES:
                    log_lines = log_lines[-MAX_LOG_LINES:]
            except UnicodeDecodeError:
                log_lines.append("� (非対応文字)")
    pipe.close()

def start_bot():
    global bot_process
    if bot_process and bot_process.poll() is None:
        print(Fore.YELLOW + "⚠ Botはすでに起動しています。")
        return
    print(Fore.GREEN + "🚀 Botを起動中...")
    bot_process = subprocess.Popen(
        [sys.executable, BOT_FILE],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace"
    )
    threading.Thread(target=enqueue_output, args=(bot_process.stdout,), daemon=True).start()
    time.sleep(1)

def stop_bot():
    global bot_process
    if bot_process and bot_process.poll() is None:
        print(Fore.RED + "⏹ Botを停止中...")
        bot_process.terminate()
        try:
            bot_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            bot_process.kill()
        bot_process = None
    else:
        print(Fore.YELLOW + "⚠ Botは起動していません。")

def restart_bot():
    stop_bot()
    time.sleep(RESTART_DELAY)
    start_bot()

def show_menu():
    os.system("cls" if os.name == "nt" else "clear")
    status = Fore.GREEN + "🟢 Running" if bot_process and bot_process.poll() is None else Fore.RED + "🔴 Stopped"
    print("="*40)
    print("        Bot Control Menu")
    print("="*40)
    print(f"Bot Status: {status}")
    print("-"*40)
    print("start    - Botを起動")
    print("stop     - Botを停止")
    print("restart  - Botを再起動")
    print("log      - 最新ログ表示")
    print("exit     - 管理スクリプト終了")
    print("-"*40)
    print(f"----- Bot Log (最新{MAX_LOG_LINES}行) -----")
    for line in log_lines[-MAX_LOG_LINES:]:
        print(line)
    print("------------------------------")

def main():
    start_bot()
    while True:
        show_menu()
        cmd = input("Command: ").strip().lower()
        if cmd == "start":
            start_bot()
        elif cmd == "stop":
            stop_bot()
        elif cmd == "restart":
            restart_bot()
        elif cmd == "log":
            print("\n".join(log_lines[-MAX_LOG_LINES:]))
            input("Enterで戻る...")
        elif cmd == "exit":
            stop_bot()
            break
        else:
            print(Fore.RED + "❌ 不明なコマンドです。")
            time.sleep(1)

if __name__ == "__main__":
    main()

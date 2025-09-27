import discord
from discord.ext import commands
import json
import os
from dotenv import load_dotenv

# ======================
# トークン読み込み
# ======================
load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN")
if not TOKEN:
    print("❌ DISCORD_BOT_TOKEN が設定されていません")
    exit()

# ======================
# Intents 設定
# ======================
intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix="^^", intents=intents)

# ======================
# データ
# ======================
WHITELIST = [1118799600816492626]  # 初期ホワイトリスト
user_join_counts = {}
MAX_KICK_COUNT = 1
MAX_BAN_COUNT = 3
INSTANT_KICK = False
INSTANT_BAN = False
STATE_JSON = "state.json"
STATE_TXT = "state.txt"

# ======================
# データ保存/読み込み
# ======================
def save_state():
    data = {
        "user_join_counts": user_join_counts,
        "whitelist": WHITELIST,
        "max_kick": MAX_KICK_COUNT,
        "max_ban": MAX_BAN_COUNT,
        "instant_kick": INSTANT_KICK,
        "instant_ban": INSTANT_BAN
    }
    # JSON保存
    with open(STATE_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    # TXT保存（読みやすい形式）
    with open(STATE_TXT, "w", encoding="utf-8") as f:
        f.write("=== Bot State TXT ===\n")
        f.write(f"ホワイトリスト: {WHITELIST}\n")
        f.write(f"キックまでの回数: {MAX_KICK_COUNT}\n")
        f.write(f"BANまでの回数: {MAX_BAN_COUNT}\n")
        f.write(f"入室即キックモード: {INSTANT_KICK}\n")
        f.write(f"入室即BANモード: {INSTANT_BAN}\n")
        f.write("参加回数:\n")
        for uid, cnt in user_join_counts.items():
            f.write(f"  {uid}: {cnt}\n")

def load_state():
    global user_join_counts, WHITELIST, MAX_KICK_COUNT, MAX_BAN_COUNT, INSTANT_KICK, INSTANT_BAN
    if os.path.exists(STATE_JSON):
        with open(STATE_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
            user_join_counts = data.get("user_join_counts", {})
            WHITELIST = data.get("whitelist", WHITELIST)
            MAX_KICK_COUNT = data.get("max_kick", MAX_KICK_COUNT)
            MAX_BAN_COUNT = data.get("max_ban", MAX_BAN_COUNT)
            INSTANT_KICK = data.get("instant_kick", INSTANT_KICK)
            INSTANT_BAN = data.get("instant_ban", INSTANT_BAN)

# ======================
# 管理者チェック
# ======================
def is_admin():
    async def predicate(ctx):
        return ctx.author.guild_permissions.administrator
    return commands.check(predicate)

# ======================
# Botイベント
# ======================
@bot.event
async def on_ready():
    load_state()
    print(f"✅ Bot 起動: {bot.user}")

@bot.event
async def on_member_join(member):
    if member.bot or member.id in WHITELIST:
        return

    user_join_counts[member.id] = user_join_counts.get(member.id, 0) + 1
    count = user_join_counts[member.id]

    try:
        msg = ""
        if INSTANT_BAN:
            await member.ban(reason="入室即BANモードON")
            msg = f"⛔ {member} を即BANしました"
        elif INSTANT_KICK:
            await member.kick(reason="入室即キックモードON")
            msg = f"⚠ {member} を即キックしました"
        elif count >= MAX_BAN_COUNT:
            await member.ban(reason=f"{count}回目の参加: 自動BAN")
            msg = f"⛔ {member} を自動BANしました (参加回数 {count})"
        elif count >= MAX_KICK_COUNT:
            await member.kick(reason=f"{count}回目の参加: 自動キック")
            msg = f"⚠ {member} を自動キックしました (参加回数 {count})"

        print(msg)
        channel = discord.utils.get(member.guild.text_channels, name="general")
        if channel and msg:
            await channel.send(msg)
    except Exception as e:
        print(f"❌ 処理失敗: {e}")

    save_state()

# ======================
# 管理者コマンド
# ======================
@bot.command()
@is_admin()
async def addwhitelist(ctx, user_id: int):
    if user_id not in WHITELIST:
        WHITELIST.append(user_id)
        save_state()
        await ctx.send(f"✅ ユーザー {user_id} をホワイトリストに追加しました")
    else:
        await ctx.send("⚠ すでにホワイトリストに存在します")

@bot.command()
@is_admin()
async def removewhitelist(ctx, user_id: int):
    if user_id in WHITELIST:
        WHITELIST.remove(user_id)
        save_state()
        await ctx.send(f"✅ ユーザー {user_id} をホワイトリストから削除しました")
    else:
        await ctx.send("⚠ ユーザーはホワイトリストに存在しません")

@bot.command()
@is_admin()
async def resetcount(ctx, user_id: int):
    if user_id in user_join_counts:
        user_join_counts[user_id] = 0
        save_state()
        await ctx.send(f"✅ ユーザー {user_id} の参加回数をリセットしました")
    else:
        await ctx.send(f"⚠ ユーザー {user_id} の参加回数はありません")

@bot.command()
@is_admin()
async def resetall(ctx):
    global user_join_counts
    user_join_counts = {}
    save_state()
    await ctx.send("✅ 全員の参加回数をリセットしました")

@bot.command()
@is_admin()
async def setkick(ctx, count: int):
    global MAX_KICK_COUNT
    MAX_KICK_COUNT = count
    save_state()
    await ctx.send(f"✅ キック発動回数を {count} 回に設定しました")

@bot.command()
@is_admin()
async def setban(ctx, count: int):
    global MAX_BAN_COUNT
    MAX_BAN_COUNT = count
    save_state()
    await ctx.send(f"✅ BAN発動回数を {count} 回に設定しました")

@bot.command()
@is_admin()
async def instantkick(ctx, mode: str):
    global INSTANT_KICK
    if mode.lower() in ["on", "off"]:
        INSTANT_KICK = mode.lower() == "on"
        save_state()
        await ctx.send(f"✅ 入室即キックモードを {mode.upper()} に設定しました")
    else:
        await ctx.send("❌ on/off を指定してください")

@bot.command()
@is_admin()
async def instantban(ctx, mode: str):
    global INSTANT_BAN
    if mode.lower() in ["on", "off"]:
        INSTANT_BAN = mode.lower() == "on"
        save_state()
        await ctx.send(f"✅ 入室即BANモードを {mode.upper()} に設定しました")
    else:
        await ctx.send("❌ on/off を指定してください")

@bot.command()
@is_admin()
async def list(ctx):
    text = "📝 現在の状態\n"
    text += f"ホワイトリスト: {WHITELIST}\n"
    text += f"キックまでの回数設定: {MAX_KICK_COUNT}\n"
    text += f"BANまでの回数設定: {MAX_BAN_COUNT}\n"
    text += f"入室即キックモード: {'ON' if INSTANT_KICK else 'OFF'}\n"
    text += f"入室即BANモード: {'ON' if INSTANT_BAN else 'OFF'}\n"
    text += f"参加回数:\n"
    for uid, cnt in user_join_counts.items():
        text += f"  {uid}: {cnt}\n"
    await ctx.send(f"```\n{text}\n```")

@bot.command()
@is_admin()
async def export(ctx):
    save_state()
    await ctx.send("✅ 状態を JSON と TXT に保存しました (state.json / state.txt)")

@bot.command(name="import")
@is_admin()
async def import_(ctx):
    if ctx.message.attachments:
        attachment = ctx.message.attachments[0]
        content = await attachment.read()
        data = json.loads(content)
        global user_join_counts, WHITELIST, MAX_KICK_COUNT, MAX_BAN_COUNT, INSTANT_KICK, INSTANT_BAN
        user_join_counts = data.get("user_join_counts", {})
        WHITELIST = data.get("whitelist", [])
        MAX_KICK_COUNT = data.get("max_kick", MAX_KICK_COUNT)
        MAX_BAN_COUNT = data.get("max_ban", MAX_BAN_COUNT)
        INSTANT_KICK = data.get("instant_kick", INSTANT_KICK)
        INSTANT_BAN = data.get("instant_ban", INSTANT_BAN)
        save_state()
        await ctx.send("✅ データを復元しました")
    else:
        await ctx.send("❌ 添付ファイルがありません")

@bot.command()
@is_admin()
async def adminhelp(ctx):
    help_text = (
        "🛠 管理者コマンド一覧（超わかりやすい）🛠\n\n"
        "^^addwhitelist <ユーザーID>   → 指定ユーザーをホワイトリストに追加\n"
        "^^removewhitelist <ユーザーID> → 指定ユーザーをホワイトリストから削除\n"
        "^^resetcount <ユーザーID>      → 指定ユーザーの参加回数をリセット\n"
        "^^resetall                     → 全員の参加回数をリセット\n"
        "^^setkick <回数>               → キックまでの参加回数の上限を設定\n"
        "^^setban <回数>                → BANまでの参加回数の上限を設定\n"
        "^^instantkick on/off            → 入った瞬間にキックするモードON/OFF\n"
        "^^instantban on/off             → 入った瞬間にBANするモードON/OFF\n"
        "^^list                         → ホワイトリスト・参加回数・設定を表示\n"
        "^^export                       → 設定・参加回数・ホワイトリストをJSON/TXTに保存\n"
        "^^import                       → JSONから状態を復元（添付必須）\n\n"
        "💡 すべてのコマンドは管理者専用です\n"
        "💡 <> 内はユーザーIDや数字を必ず入れてください\n"
        "💡 on/off は半角小文字でもOKです"
    )
    await ctx.send(f"```\n{help_text}\n```")

# ======================
# Bot起動
# ======================
bot.run(TOKEN)

import discord
from discord.ext import commands, tasks
from discord import app_commands
import sqlite3
import random
import datetime
import time
import os
import asyncio
from dotenv import load_dotenv

# Load biến môi trường
load_dotenv()
TOKEN = os.getenv('BOT_TOKEN')

# --- CẤU HÌNH CƠ BẢN ---
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

active_sessions = set()

# --- KẾT NỐI DATABASE (SQLite) ---
conn = sqlite3.connect('economy.db')
c = conn.cursor()

c.execute('''CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY, 
                balance INTEGER DEFAULT 0, 
                last_daily TIMESTAMP)''')

c.execute('''CREATE TABLE IF NOT EXISTS server_config (
                guild_id INTEGER PRIMARY KEY, 
                default_channel_id INTEGER)''')
conn.commit()

# --- HÀM HỖ TRỢ DATABASE ---
def get_user(user_id):
    c.execute('SELECT balance, last_daily FROM users WHERE user_id = ?', (user_id,))
    result = c.fetchone()
    if result is None:
        c.execute('INSERT INTO users (user_id, balance) VALUES (?, ?)', (user_id, 10000))
        conn.commit()
        return (10000, None)
    return result

def update_balance(user_id, amount):
    balance, _ = get_user(user_id)
    c.execute('UPDATE users SET balance = ? WHERE user_id = ?', (balance + amount, user_id))
    conn.commit()

def get_default_channel(guild_id):
    c.execute('SELECT default_channel_id FROM server_config WHERE guild_id = ?', (guild_id,))
    result = c.fetchone()
    return result[0] if result else None

# --- VÒNG LẶP THAY ĐỔI TRẠNG THÁI (SPLASH) ---
@tasks.loop(minutes=5)
async def change_status():
    statuses = [
        discord.Game(name="/help | 🎲 Mở sòng Tài Xỉu"),
        discord.Activity(type=discord.ActivityType.watching, name="bảng xếp hạng đại gia"),
        discord.Game(name="🎮 Check shop Valorant"),
        discord.Activity(type=discord.ActivityType.playing, name="⛏️ Đào kim cương Minecraft"),
        discord.Activity(type=discord.ActivityType.listening, name="nhạc Chill Rap / Indie")
    ]
    status = random.choice(statuses)
    await bot.change_presence(activity=status)

# --- GIAO DIỆN HỘP THOẠI NHẬP TIỀN CƯỢC (MODAL) ---
class BetModal(discord.ui.Modal):
    def __init__(self, choice: str, session_bets: dict):
        super().__init__(title=f'Vé Cược: {choice}')
        self.choice = choice
        self.session_bets = session_bets
        
        self.amount_input = discord.ui.TextInput(
            label='Số tiền cược (VNĐ)',
            placeholder='Ví dụ: 50000',
            style=discord.TextStyle.short,
            required=True
        )
        self.add_item(self.amount_input)

    async def on_submit(self, interaction: discord.Interaction):
        amount_str = self.amount_input.value
        
        if not amount_str.isdigit():
            await interaction.response.send_message("❌ Vui lòng chỉ nhập số nguyên!", ephemeral=True)
            return
        
        amount = int(amount_str)
        if amount <= 0:
            await interaction.response.send_message("❌ Số tiền cược không hợp lệ!", ephemeral=True)
            return

        user_id = interaction.user.id
        
        if user_id in self.session_bets:
            await interaction.response.send_message("❌ Bạn đã vào tiền ván này rồi! Vui lòng chờ ván sau.", ephemeral=True)
            return

        balance, _ = get_user(user_id)
        if balance < amount:
            await interaction.response.send_message(f"❌ Ví bạn chỉ còn **{balance:,} VNĐ**. Ra gầm cầu ngủ nhé!", ephemeral=True)
            return

        update_balance(user_id, -amount)
        
        self.session_bets[user_id] = {
            'user': interaction.user,
            'choice': self.choice,
            'amount': amount
        }
        
        await interaction.response.send_message(f"✅ Giao dịch thành công! Bạn đã cược **{amount:,} VNĐ** vào cửa **{self.choice}**.", ephemeral=True)

# --- GIAO DIỆN NÚT BẤM CHỌN CỬA (VIEW) ---
class BetView(discord.ui.View):
    def __init__(self, session_bets: dict):
        super().__init__(timeout=None)
        self.session_bets = session_bets

    @discord.ui.button(label="Tài (11-18)", style=discord.ButtonStyle.danger, custom_id="btn_tai")
    async def btn_tai(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(BetModal("Tài", self.session_bets))

    @discord.ui.button(label="Xỉu (3-10)", style=discord.ButtonStyle.primary, custom_id="btn_xiu")
    async def btn_xiu(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(BetModal("Xỉu", self.session_bets))

    @discord.ui.button(label="Chẵn", style=discord.ButtonStyle.success, custom_id="btn_chan")
    async def btn_chan(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(BetModal("Chẵn", self.session_bets))

    @discord.ui.button(label="Lẻ", style=discord.ButtonStyle.secondary, custom_id="btn_le")
    async def btn_le(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(BetModal("Lẻ", self.session_bets))

# --- SỰ KIỆN KHI BOT ONLINE ---
@bot.event
async def on_ready():
    print('=================================')
    print(f'🔥 Bot {bot.user.name} đã sẵn sàng! 🔥')
    try:
        synced = await bot.tree.sync()
        print(f"✅ Đã đồng bộ {len(synced)} Slash Commands!")
    except Exception as e:
        print(f"❌ Lỗi đồng bộ lệnh: {e}")
    print('=================================')
    if not change_status.is_running():
        change_status.start()

# --- LỆNH TÀI XỈU (CƠ CHẾ NHÀ CÁI MỚI) ---
@bot.tree.command(name="tx", description="Mở sòng Tài Xỉu & Chẵn Lẻ. Tự động đóng sau 1 phút.")
async def tx(interaction: discord.Interaction):
    default_channel_id = get_default_channel(interaction.guild.id)
    if default_channel_id and interaction.channel.id != default_channel_id:
        await interaction.response.send_message(f"❌ Vui lòng sang kênh <#{default_channel_id}> để mở sòng.", ephemeral=True)
        return

    if interaction.channel.id in active_sessions:
        await interaction.response.send_message("❌ Kênh này đang có một sòng mở rồi. Hãy cược ở sòng đó nhé!", ephemeral=True)
        return

    active_sessions.add(interaction.channel.id)
    session_bets = {}
    
    end_time = int(time.time()) + 60
    
    view = BetView(session_bets)
    
    embed = discord.Embed(title="🎰 SÒNG BÀI ĐÃ MỞ: XIN MỜI XUỐNG XÁC 🎰", color=discord.Color.gold())
    embed.add_field(name="Thể loại cược", value="🎲 Tài / Xỉu & Chẵn / Lẻ", inline=False)
    embed.add_field(name="⏱️ Đóng cược sau:", value=f"<t:{end_time}:R>", inline=False)
    embed.set_footer(text="Bấm vào các nút bên dưới để chọn cửa. Bạn chỉ được chốt đơn 1 lần!")
    
    await interaction.response.send_message(embed=embed, view=view)
    
    await asyncio.sleep(60)
    
    active_sessions.remove(interaction.channel.id)
    
    for child in view.children:
        child.disabled = True
    try:
        original_msg = await interaction.original_response()
        closed_embed = discord.Embed(title="⛔ SÒNG ĐÃ ĐÓNG: NHÀ CÁI ĐANG LẮC ⛔", color=discord.Color.dark_red())
        await original_msg.edit(embed=closed_embed, view=view)
    except Exception:
        pass

    # Thuật toán lắc xúc xắc (Bỏ Unicode nhỏ, dùng Emoji to)
    dice = [random.randint(1, 6) for _ in range(3)]
    total = sum(dice)
    
    res_tx = "Tài" if total >= 11 else "Xỉu"
    res_cl = "Chẵn" if total % 2 == 0 else "Lẻ"
    
    # Chuyển đổi thành emoji xúc xắc to rõ ràng
    d1 = f"🎲 {dice[0]}"
    d2 = f"🎲 {dice[1]}"
    d3 = f"🎲 {dice[2]}"

    result_lines = []
    
    if not session_bets:
        result_lines.append("🪹 Trắng bảng! Không có đại gia nào cược ván này.")
    else:
        for uid, data in session_bets.items():
            user = data['user']
            choice = data['choice']
            amount = data['amount']
            
            if choice == res_tx or choice == res_cl:
                win_amount = amount * 2
                update_balance(uid, win_amount)
                result_lines.append(f"🟢 {user.mention} cược **{choice}**: Thắng **+{amount:,} VNĐ**")
            else:
                result_lines.append(f"🔴 {user.mention} cược **{choice}**: Thua trắng **-{amount:,} VNĐ**")

    winners_text = "\n".join(result_lines)
    if len(winners_text) > 1000:
        winners_text = winners_text[:950] + "\n*(...và rất nhiều người khác!)*"

    res_embed = discord.Embed(title="🎲 KẾT QUẢ MỞ BÁT 🎲", color=discord.Color.green())
    
    # Hiển thị to đùng bằng thẻ ##
    res_embed.add_field(name="Xúc Xắc", value=f"## {d1}  |  {d2}  |  {d3}", inline=False)
    res_embed.add_field(name="Kết Quả", value=f"**TỔNG {total}  —  {res_tx.upper()}  —  {res_cl.upper()}**", inline=False)
    res_embed.add_field(name="📋 BẢNG TỔNG KẾT", value=winners_text, inline=False)
    
    await interaction.channel.send(embed=res_embed)

# --- CÁC LỆNH KHÁC ---
@bot.tree.command(name="help", description="Xem hướng dẫn sử dụng")
async def help_cmd(interaction: discord.Interaction):
    embed = discord.Embed(title="📜 Hướng Dẫn Sử Dụng", color=discord.Color.gold())
    embed.add_field(name="`/setchannel [kênh]`", value="👑 (Admin) Cài đặt kênh chơi game.", inline=False)
    embed.add_field(name="`/daily`", value="Điểm danh nhận tiền hằng ngày.", inline=False)
    embed.add_field(name="`/bal`", value="Xem số dư tài khoản.", inline=False)
    embed.add_field(name="`/pay [người_nhận] [số_tiền]`", value="Chuyển tiền.", inline=False)
    embed.add_field(name="`/tx`", value="Mở sòng tài xỉu đa người chơi.", inline=False)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="setchannel", description="Thiết lập kênh mặc định để chơi game")
@app_commands.default_permissions(administrator=True)
async def setchannel(interaction: discord.Interaction, channel: discord.TextChannel = None):
    target_channel = channel or interaction.channel
    c.execute('INSERT OR REPLACE INTO server_config (guild_id, default_channel_id) VALUES (?, ?)', (interaction.guild.id, target_channel.id))
    conn.commit()
    embed = discord.Embed(title="⚙️ Cấu Hình Bàn Chơi", description=f"Đã mở sòng tại: {target_channel.mention}", color=discord.Color.orange())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="bal", description="Kiểm tra số dư trong ví của bạn")
async def bal(interaction: discord.Interaction):
    balance, _ = get_user(interaction.user.id)
    embed = discord.Embed(title="💳 Ví Tiền", description=f"Số dư hiện tại: **{balance:,} VNĐ**", color=discord.Color.gold())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="daily", description="Điểm danh mỗi 24h")
async def daily(interaction: discord.Interaction):
    user_id = interaction.user.id
    balance, last_daily = get_user(user_id)
    now = datetime.datetime.now()

    if last_daily:
        last_daily_time = datetime.datetime.fromisoformat(last_daily)
        if (now - last_daily_time).days < 1:
            time_left = datetime.timedelta(days=1) - (now - last_daily_time)
            hours, remainder = divmod(time_left.seconds, 3600)
            minutes, _ = divmod(remainder, 60)
            await interaction.response.send_message(f"❌ Bạn đã nhận lương rồi! Quay lại sau **{hours} giờ {minutes} phút** nữa nhé.", ephemeral=True)
            return

    reward = random.randint(10, 100) * 1000 
    update_balance(user_id, reward)
    c.execute('UPDATE users SET last_daily = ? WHERE user_id = ?', (now.isoformat(), user_id))
    conn.commit()
    embed = discord.Embed(title="🎁 Nhận Lương Hằng Ngày", description=f"Nhân phẩm bùng nổ! Bạn nhận được **{reward:,} VNĐ**.\n💰 Số dư: **{balance + reward:,} VNĐ**", color=discord.Color.green())
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="pay", description="Chuyển tiền cho người khác")
async def pay(interaction: discord.Interaction, member: discord.Member, amount: int):
    if amount <= 0:
        await interaction.response.send_message("❌ Số tiền chuyển phải lớn hơn 0!", ephemeral=True)
        return
    if member.id == interaction.user.id:
        await interaction.response.send_message("❌ Không thể tự chuyển tiền!", ephemeral=True)
        return
    sender_balance, _ = get_user(interaction.user.id)
    if sender_balance < amount:
        await interaction.response.send_message("❌ Bạn không đủ tiền!", ephemeral=True)
        return

    update_balance(interaction.user.id, -amount)
    update_balance(member.id, amount)
    embed = discord.Embed(title="💸 Giao Dịch Thành Công", description=f"Đã chuyển khoản **{amount:,} VNĐ** tới {member.mention}.", color=discord.Color.green())
    await interaction.response.send_message(embed=embed)

# --- KHỞI CHẠY BOT ---
if TOKEN:
    bot.run(TOKEN)
else:
    print("❌ Lỗi: Không tìm thấy 'BOT_TOKEN' trong file .env!")
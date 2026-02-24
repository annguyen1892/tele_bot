from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.request import HTTPXRequest
import httpx
from datetime import datetime, timedelta

# Thay 'YOUR_TOKEN_HERE' bằng mã Token bạn lấy từ BotFather
TOKEN = '8658467837:AAFnSzlhN_SNqfu9P9ERTIASN-hiFhNjkuo'

FOOTBALL_API_KEY = 'f640785d40a54f949881f9283d7155d3'
EPL_ID = 2021 # ID của Ngoại hạng Anh trên Football-Data.org


async def get_epl_matches_7_days():
    url = f"https://api.football-data.org/v4/competitions/{EPL_ID}/matches"
    headers = {'X-Auth-Token': FOOTBALL_API_KEY}
    
    # 1. Tính toán khoảng thời gian 7 ngày
    now = datetime.now()
    date_from = now.strftime('%Y-%m-%d')
    date_to = (now + timedelta(days=7)).strftime('%Y-%m-%d')
    
    params = {
        'dateFrom': date_from,
        'dateTo': date_to
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, params=params)
            if response.status_code == 200:
                data = response.json()
                matches = data.get('matches', [])
                
                if not matches:
                    return "Trong 7 ngày tới không có trận Ngoại hạng Anh nào!"
                
                # 2. Gom nhóm trận đấu theo ngày để tin nhắn gọn gàng
                schedule = {}
                for m in matches:
                    utc_time = datetime.strptime(m['utcDate'], "%Y-%m-%dT%H:%M:%SZ")
                    vn_time = utc_time + timedelta(hours=7)
                    
                    day_str = vn_time.strftime('%d/%m/%Y')  # Key là ngày
                    match_info = f"  • {vn_time.strftime('%H:%M')} | {m['homeTeam']['shortName']} vs {m['awayTeam']['shortName']}"
                    
                    if day_str not in schedule:
                        schedule[day_str] = []
                    schedule[day_str].append(match_info)
                
                # 3. Tạo nội dung tin nhắn
                msg = "🗓️ LỊCH EPL 7 NGÀY TỚI:\n"
                for day, match_list in schedule.items():
                    msg += f"\n📅 Ngày {day}:\n"
                    msg += "\n".join(match_list) + "\n"
                
                return msg
            elif response.status_code == 429:
                return "Mày bấm nhanh quá, API nó chặn rồi. Đợi 1 phút sau thử lại."
            else:
                return f"Lỗi API ({response.status_code})"
    except Exception as e:
        return f"Lỗi hệ thống: {e}"


async def epl(update: Update, context: ContextTypes.DEFAULT_TYPE):
    status_msg = await update.message.reply_text("Đang tải lịch thi đấu 7 ngày tới...")
    result = await get_epl_matches_7_days()
    await status_msg.edit_text(result)

# Hàm xử lý lệnh /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Chúc mừng năm mới! Tôi là Bot trực chiến 2026 đây. Bạn cần gì nào?")

# Hàm xử lý khi người dùng nhắn tin bình thường
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text_nhan_duoc = update.message.text
    await update.message.reply_text(f"Bạn vừa nói: {text_nhan_duoc}")

if __name__ == '__main__':
    # Khởi tạo ứng dụng
    request = HTTPXRequest(connect_timeout=30, read_timeout=30)
    app = ApplicationBuilder().token(TOKEN).request(request).build()

    # Thêm bộ lọc lệnh /start
    app.add_handler(CommandHandler("start", start))
    
    app.add_handler(CommandHandler("epl", epl))

    # Thêm bộ lọc tin nhắn văn bản (không phải lệnh)
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), echo))

    print("Bot đang chạy rồi nha...")
    app.run_polling(timeout=30, bootstrap_retries=-1)


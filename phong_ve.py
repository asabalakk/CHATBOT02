import os

def xu_ly_ve(bot, message):
    bot.reply_to(message, "🎨 Phòng Vẽ đã sẵn sàng! (Sếp gắn hàm gọi API vẽ ảnh vào đây)")
    # Nhớ thêm lệnh xóa file tạm sau khi gửi ảnh:
    # if os.path.exists("temp.png"): os.remove("temp.png")

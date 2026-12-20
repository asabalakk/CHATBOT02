import os
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ID Nhóm Telegram làm Kho Lưu Trữ Ảnh Vĩnh Viễn
STORAGE_GROUP_ID = -5189433798

# Bộ nhớ lưu cặp ten_anh -> tuple (loai_file, file_id)
saved_images = {}

def gui_media(bot, chat_id, media_info, caption, reply_markup=None):
    loai, file_id = media_info
    if loai == "doc":
        bot.send_document(chat_id, file_id, caption=caption, reply_markup=reply_markup, parse_mode="Markdown")
    elif loai == "video":
        bot.send_video(chat_id, file_id, caption=caption, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        bot.send_photo(chat_id, file_id, caption=caption, reply_markup=reply_markup, parse_mode="Markdown")

def xu_ly_tiet_kiem(bot, message, admin_id):
    text = (message.text or "").strip()
    chat_id = message.chat.id

    # 1. LỆNH /luuanh <tên_ảnh>
    if text.startswith(("/luuanh", "/luuvid")):
        parts = text.split(maxsplit=1)
        if len(parts) < 2 or not parts[1].strip():
            bot.reply_to(message, "⚠️ Sếp nhập thiếu tên ảnh rồi! Ví dụ: Reply vào một bức ảnh và gõ `/luuanh logo`", parse_mode="Markdown")
            return

        key_name = "".join(c for c in parts[1].strip().lower() if c.isalnum() or c == "_")
        if not key_name:
            bot.reply_to(message, "⚠️ Tên ảnh chỉ nên dùng chữ cái không dấu hoặc số (ví dụ: `logo`, `a_cafe`).", parse_mode="Markdown")
            return

        # Nhận diện cả Ảnh thường (photo) lẫn File ảnh gốc 8K (document)
        if message.reply_to_message and message.reply_to_message.photo:
            media_info = ("photo", message.reply_to_message.photo[-1].file_id)
        elif message.reply_to_message and message.reply_to_message.document:
            media_info = ("doc", message.reply_to_message.document.file_id)
        else:
            bot.reply_to(message, "❌ Sếp hãy **Reply (Trả lời) thẳng vào bức ảnh** muốn lưu rồi gõ `/luuanh " + key_name + "` nhé!", parse_mode="Markdown")
            return

        try:
            gui_media(
                bot,
                STORAGE_GROUP_ID,
                media_info,
                caption=f"💾 **KHO PHÒNG TIẾT KIỆM:** `#{key_name}`\n♻️ Dùng lại bằng lệnh: `/layanh {key_name}`"
            )
            saved_images[key_name] = media_info
        except Exception as e:
            bot.reply_to(message, f"⚠️ Lỗi khi đẩy vào Nhóm Kho `{STORAGE_GROUP_ID}`: `{e}`", parse_mode="Markdown")
            return

        bot.reply_to(
            message,
            f"✅ **Đã cất bản gốc vào Phòng Tiết Kiệm!**\n📌 Tên gọi: `{key_name}`\n💡 Lần sau Sếp chỉ cần bấm nút **📂 Kho Ảnh 0đ** hoặc gõ `/layanh {key_name}` là có ngay, tốn **0 đồng**!",
            parse_mode="Markdown"
        )

    # 2. LỆNH /layanh <tên_ảnh>
    elif text.startswith(("/layanh", "/layvid")):
        parts = text.split(maxsplit=1)
        if len(parts) < 2 or not parts[1].strip():
            bot.reply_to(message, "⚠️ Sếp muốn lấy ảnh nào? Gõ `/dsanh` để xem danh sách nhé!", parse_mode="Markdown")
            return

        key_name = "".join(c for c in parts[1].strip().lower() if c.isalnum() or c == "_")
        media_info = saved_images.get(key_name)

        if not media_info:
            bot.reply_to(message, f"❌ Không tìm thấy ảnh tên `{key_name}` trong bộ nhớ. Gõ `/dsanh` hoặc bấm nút **📂 Kho Ảnh 0đ** nhé!", parse_mode="Markdown")
            return

        gui_media(
            bot,
            chat_id,
            media_info,
            caption=f"♻️ **Ảnh lấy từ Phòng Tiết Kiệm:** `{key_name}`\n💰 *Tiết kiệm 100% chi phí tạo mới!*"
        )

    # 3. LỆNH /dsanh
    elif text.startswith(("/dsanh", "/dsvid")):
        mo_menu_kho_anh(bot, chat_id)

def mo_menu_kho_anh(bot, chat_id):
    if not saved_images:
        bot.send_message(
            chat_id,
            "📭 **Kho ảnh Phòng Tiết Kiệm đang trống!**\n\n💡 **Cách cất ảnh:** Sếp chỉ cần **Reply (Trả lời)** vào một bức ảnh bất kỳ rồi gõ `/luuanh ten_anh` (ví dụ: `/luuanh a_cafe`).",
            parse_mode="Markdown"
        )
        return

    kb = InlineKeyboardMarkup(row_width=2)
    nut_list = [InlineKeyboardButton(f"🖼 {k}", callback_data=f"layanh_{k}") for k in saved_images.keys()]
    kb.add(*nut_list)
    bot.send_message(
        chat_id,
        "📂 **KHO PHÒNG TIẾT KIỆM (MIỄN PHÍ 0Đ)**\n👇 Sếp chạm vào tên ảnh bên dưới để lấy bản gốc ra dùng ngay:",
        reply_markup=kb,
        parse_mode="Markdown"
    )

def xu_ly_nut_tiet_kiem(bot, call):
    data = call.data
    chat_id = call.message.chat.id
    if data == "btn_luuanh":
        bot.answer_callback_query(call.id)
        bot.send_message(
            chat_id,
            "💾 **HƯỚNG DẪN CẤT ẢNH VÀO KHO:**\n1️⃣ Tìm bức ảnh Sếp muốn lưu trên Telegram.\n2️⃣ Vuốt/nhấn **Reply (Trả lời)** vào bức ảnh đó.\n3️⃣ Gõ `/luuanh ten_anh` (ví dụ: `/luuanh a_cafe` hoặc `/luuanh logo`).\n\n✅ Ảnh bản gốc sẽ tự động cất vào Nhóm Kho vĩnh viễn!",
            parse_mode="Markdown"
        )
    elif data == "btn_khoanh":
        bot.answer_callback_query(call.id)
        mo_menu_kho_anh(bot, chat_id)
    elif data.startswith("layanh_"):
        key_name = data.replace("layanh_", "", 1)
        media_info = saved_images.get(key_name)
        if not media_info:
            bot.answer_callback_query(call.id, "❌ Không tìm thấy ảnh này trong RAM!", show_alert=True)
            return
        bot.answer_callback_query(call.id, f"♻️ Đang xuất bản gốc {key_name}...")
        gui_media(
            bot,
            chat_id,
            media_info,
            caption=f"♻️ **Ảnh lấy từ Phòng Tiết Kiệm:** `{key_name}`\n💰 *Tiết kiệm 100% chi phí tạo mới!*"
        )

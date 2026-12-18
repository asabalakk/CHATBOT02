import os

# ID Nhóm Telegram làm Kho Lưu Trữ Ảnh Vĩnh Viễn
STORAGE_GROUP_ID = -5189433798

# Bộ nhớ lưu cặp ten_anh -> Telegram file_id
saved_images = {}

def xu_ly_tiet_kiem(bot, message, admin_id):
    text = (message.text or "").strip()
    chat_id = message.chat.id

    # 1. LỆNH /luuanh <tên_ảnh>
    if text.startswith("/luuanh"):
        parts = text.split(maxsplit=1)
        if len(parts) < 2 or not parts[1].strip():
            bot.reply_to(message, "⚠️ Sếp nhập thiếu tên ảnh rồi! Ví dụ: Reply vào một bức ảnh và gõ `/luuanh logo`", parse_mode="Markdown")
            return

        key_name = "".join(c for c in parts[1].strip().lower() if c.isalnum() or c == "_")
        if not key_name:
            bot.reply_to(message, "⚠️ Tên ảnh chỉ nên dùng chữ cái không dấu hoặc số (ví dụ: `logo`, `banner_tet`).", parse_mode="Markdown")
            return

        # Lấy file_id từ ảnh được Reply
        if message.reply_to_message and message.reply_to_message.photo:
            file_id = message.reply_to_message.photo[-1].file_id
        elif message.reply_to_message and message.reply_to_message.document:
            file_id = message.reply_to_message.document.file_id
        else:
            bot.reply_to(message, "❌ Sếp hãy **Reply (Trả lời) thẳng vào bức ảnh** muốn lưu rồi gõ `/luuanh " + key_name + "` nhé!", parse_mode="Markdown")
            return

        saved_images[key_name] = file_id
        try:
            bot.send_photo(
                STORAGE_GROUP_ID,
                file_id,
                caption=f"💾 **KHO PHÒNG TIẾT KIỆM:** `#{key_name}`\n♻️ Dùng lại bằng lệnh: `/layanh {key_name}`",
                parse_mode="Markdown"
            )
        except Exception as e:
            bot.reply_to(message, f"⚠️ Đã lưu tạm vào RAM nhưng chưa đẩy được vào Nhóm Kho (Sếp kiểm tra lại ID nhóm `{STORAGE_GROUP_ID}` và quyền Admin của bot nhé!). Lỗi: `{e}`", parse_mode="Markdown")
            return

        bot.reply_to(
            message,
            f"✅ **Đã cất vào Phòng Tiết Kiệm!**\n📌 Tên gọi: `{key_name}`\n💡 Lần sau Sếp chỉ cần gõ `/layanh {key_name}` là có ngay, tốn **0 đồng**!",
            parse_mode="Markdown"
        )

    # 2. LỆNH /layanh <tên_ảnh>
    elif text.startswith("/layanh"):
        parts = text.split(maxsplit=1)
        if len(parts) < 2 or not parts[1].strip():
            bot.reply_to(message, "⚠️ Sếp muốn lấy ảnh nào? Gõ `/dsanh` để xem danh sách nhé!", parse_mode="Markdown")
            return

        key_name = "".join(c for c in parts[1].strip().lower() if c.isalnum() or c == "_")
        file_id = saved_images.get(key_name)

        if not file_id:
            bot.reply_to(message, f"❌ Không tìm thấy ảnh tên `{key_name}` trong bộ nhớ. Gõ `/dsanh` để xem danh sách hoặc vào Nhóm Kho Reply vào ảnh cũ gõ `/luuanh {key_name}` để nạp lại nha Sếp!", parse_mode="Markdown")
            return

        bot.send_photo(
            chat_id,
            file_id,
            caption=f"♻️ **Ảnh lấy từ Phòng Tiết Kiệm:** `{key_name}`\n💰 *Tiết kiệm 100% chi phí tạo mới!*",
            parse_mode="Markdown"
        )

    # 3. LỆNH /dsanh
    elif text.startswith("/dsanh"):
        if not saved_images:
            bot.reply_to(message, "📭 Kho ảnh đang trống. Sếp Reply vào một bức ảnh bất kỳ và gõ `/luuanh ten_anh` để cất vào nhé!", parse_mode="Markdown")
            return

        ds = "\n".join([f"🔹 `/layanh {k}`" for k in saved_images.keys()])
        bot.reply_to(message, f"📂 **DANH SÁCH ẢNH TRONG PHÒNG TIẾT KIỆM:**\n\n{ds}", parse_mode="Markdown")

from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

def mo_menu_kho_anh(bot, chat_id):
    if not saved_images:
        bot.send_message(
            chat_id,
            "📭 **Kho ảnh Phòng Tiết Kiệm đang trống!**\n\n💡 **Cách cất ảnh:** Sếp chỉ cần **Reply (Trả lời)** vào một bức ảnh bất kỳ rồi gõ `/luuanh ten_anh` (ví dụ: `/luuanh logo`).",
            parse_mode="Markdown"
        )
        return

    kb = InlineKeyboardMarkup(row_width=2)
    nut_list = [InlineKeyboardButton(f"🖼 {k}", callback_data=f"layanh_{k}") for k in saved_images.keys()]
    kb.add(*nut_list)
    bot.send_message(
        chat_id,
        "📂 **KHO PHÒNG TIẾT KIỆM (MIỄN PHÍ 0Đ)**\n👇 Sếp chạm vào tên ảnh bên dưới để lấy ra dùng ngay:",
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
            "💾 **HƯỚNG DẪN CẤT ẢNH VÀO KHO:**\n1️⃣ Tìm bức ảnh Sếp muốn lưu trên Telegram.\n2️⃣ Vuốt/nhấn **Reply (Trả lời)** vào bức ảnh đó.\n3️⃣ Gõ `/luuanh ten_anh` (ví dụ: `/luuanh logo` hoặc `/luuanh banner`).\n\n✅ Ảnh sẽ tự động cất vào Nhóm Kho vĩnh viễn!",
            parse_mode="Markdown"
        )
    elif data == "btn_khoanh":
        bot.answer_callback_query(call.id)
        mo_menu_kho_anh(bot, chat_id)
    elif data.startswith("layanh_"):
        key_name = data.replace("layanh_", "", 1)
        file_id = saved_images.get(key_name)
        if not file_id:
            bot.answer_callback_query(call.id, "❌ Không tìm thấy ảnh này trong RAM!", show_alert=True)
            return
        bot.answer_callback_query(call.id, f"♻️ Đang xuất ảnh {key_name}...")
        bot.send_photo(
            chat_id,
            file_id,
            caption=f"♻️ **Ảnh lấy từ Phòng Tiết Kiệm:** `{key_name}`\n💰 *Tiết kiệm 100% chi phí tạo mới!*",
            parse_mode="Markdown"
        )

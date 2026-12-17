import os
import time
import textwrap
import urllib.parse
import requests
from PIL import Image, ImageDraw, ImageFont
import phong_tien

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
if not os.path.exists(FONT_PATH):
    FONT_PATH = "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"

def lay_font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except Exception:
        return ImageFont.load_default()

def dong_dau_ban_quyen(img):
    draw = ImageDraw.Draw(img)
    w, h = img.size
    font = lay_font(max(16, w // 35))
    text = "ANGEL AI"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x, y = w - tw - 24, h - th - 24
    draw.rectangle([x - 6, y - 4, x + tw + 6, y + th + 4], fill=(0, 0, 0))
    draw.text((x, y), text, fill=(255, 215, 0), font=font)
    return img

def tao_ban_xem_truoc_chong_copy(img, ma_don):
    preview = img.copy().convert("RGBA")
    w, h = preview.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = lay_font(max(22, w // 22))
    text = f"BAN XEM TRUOC - DON {ma_don}"
    for y in range(40, h, max(120, h // 5)):
        for x in range(20, w, max(280, w // 2)):
            draw.text((x, y), text, fill=(255, 255, 255, 110), font=font)
    combined = Image.alpha_composite(preview, overlay).convert("RGB")
    combined.thumbnail((720, 720))
    return combined

def ve_chu_can_giua(img, lines, mau_chu=(255, 255, 255), bat_dau_y=0.22):
    draw = ImageDraw.Draw(img)
    w, h = img.size
    y_cursor = int(h * bat_dau_y)
    for idx, line in enumerate(lines):
        size = max(22, w // (16 if idx == 0 else 25))
        font = lay_font(size)
        wrapped = textwrap.wrap(line.strip(), width=28)
        for wline in wrapped:
            bbox = draw.textbbox((0, 0), wline, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            x = (w - tw) // 2
            for dx in (-2, 0, 2):
                for dy in (-2, 0, 2):
                    draw.text((x + dx, y_cursor + dy), wline, fill=(0, 0, 0), font=font)
            draw.text((x, y_cursor), wline, fill=mau_chu if idx == 0 else (255, 245, 200), font=font)
            y_cursor += th + 12
        y_cursor += 12
    return img

def tai_anh_ai(prompt, width=1024, height=1024):
    encoded = urllib.parse.quote(prompt)
    h = "image.pollinations"
    url = f"https://{h}.ai/prompt/{encoded}?width={width}&height={height}&nologo=true&seed={int(time.time())}"
    resp = requests.get(url, timeout=45)
    resp.raise_for_status()
    temp_file = f"goc_{int(time.time()*1000)}.jpg"
    with open(temp_file, "wb") as f:
        f.write(resp.content)
    return temp_file

def viet_content_ai(yeu_cau):
    prompt = (
        f"Bạn là chuyên gia marketing thực chiến tại Việt Nam. Hãy viết nội dung quảng cáo/bán hàng/kịch bản cực kỳ thu hút, "
        f"có emoji sinh động và lời kêu gọi hành động chốt đơn cho yêu cầu sau: {yeu_cau}"
    )
    encoded = urllib.parse.quote(prompt)
    h = "text.pollinations"
    url = f"https://{h}.ai/{encoded}"
    resp = requests.get(url, timeout=35)
    resp.raise_for_status()
    return resp.text.strip()

def xu_ly_content(bot, message, admin_id):
    parts = message.text.split(maxsplit=1)
    noi_dung = parts[1].strip() if len(parts) > 1 else ""
    if not noi_dung:
        return bot.reply_to(message, "✍️ Nhập sản phẩm/ý tưởng cần viết bài. VD: `/content Bài bán trà sữa giảm 50% khai trương`", parse_mode="Markdown")

    msg_cho = bot.reply_to(message, "✍️ AI đang viết bài bán hàng chốt đơn, đợi 5 giây...")
    try:
        bai_viet = viet_content_ai(noi_dung)
        ten_khach = message.from_user.first_name or "Khách"
        if message.from_user.id == admin_id:
            bot.edit_message_text(f"👑 *CONTENT CỦA SẾP (Miễn phí):*\n\n{bai_viet}", message.chat.id, msg_cho.message_id, parse_mode="Markdown")
        else:
            don = phong_tien.tao_don_tu_dong(message.from_user.id, ten_khach, "content", noi_dung)
            bot.edit_message_text(
                f"✨ *BÀI VIẾT HOÀN THÀNH (Đơn `{don['ma']}` - {don['gia']:,}đ):*\n\n{bai_viet}\n\n"
                f"💳 _Gõ `/donhang` để lấy mã QR thanh toán ủng hộ shop nhé!_",
                message.chat.id, msg_cho.message_id, parse_mode="Markdown"
            )
    except Exception as e:
        bot.edit_message_text(f"❌ Lỗi tạo content: {str(e)}", message.chat.id, msg_cho.message_id)

def xu_ly_ve(bot, message, admin_id):
    parts = message.text.split(maxsplit=1)
    cmd = parts[0].lower().split("@")[0].replace("/", "")
    noi_dung = parts[1].strip() if len(parts) > 1 else ""

    if not noi_dung:
        huong_dan = {
            "taoanh": "⚠️ Nhập mô tả ảnh. VD: `/taoanh 3D thiên sứ cánh vàng`",
            "banner": "⚠️ Nhập chữ trên banner. VD: `/banner ANGEL CAFE | Giảm giá 50%`",
            "logo": "⚠️ Nhập tên quán/menu cách nhau dấu `|`. VD:\n`/logo ANGEL CAFE | Trà Sữa 25k - Cà Phê 20k - Nước Ép 30k`",
            "danhthiep": "⚠️ Nhập thông tin cách nhau dấu `|`. VD:\n`/danhthiep Sếp Thịnh | CEO Angel | 0909.888.999`",
            "postcard": "⚠️ Nhập lời chúc. VD: `/postcard Chúc Mừng Sinh Nhật | Thành Công Rực Rỡ`"
        }
        return bot.reply_to(message, huong_dan.get(cmd, "⚠️ Vui lòng nhập nội dung!"), parse_mode="Markdown")

    msg_cho = bot.reply_to(message, "🎨 Phòng Vẽ đang chế tác, đợi 5-10 giây...")
    file_goc = None
    file_preview = None
    try:
        if cmd == "taoanh":
            file_goc = tai_anh_ai(f"{noi_dung}, high quality, 8k, masterpiece", 1024, 1024)
            img = Image.open(file_goc).convert("RGB")
            img = dong_dau_ban_quyen(img)
            img.save(file_goc, quality=95)
        elif cmd == "banner":
            file_goc = tai_anh_ai("luxury modern commercial advertising background, golden bokeh, clean center space, no text", 1280, 720)
            img = Image.open(file_goc).convert("RGB")
            img = ve_chu_can_giua(img, noi_dung.split("|"), mau_chu=(255, 223, 0))
            img = dong_dau_ban_quyen(img)
            img.save(file_goc, quality=95)
        elif cmd == "logo":
            file_goc = tai_anh_ai("elegant cafe restaurant menu board or emblem background, dark luxury wood and gold border, clean center, no text", 900, 1200)
            img = Image.open(file_goc).convert("RGB")
            img = ve_chu_can_giua(img, noi_dung.split("|"), mau_chu=(255, 215, 0), bat_dau_y=0.18)
            img = dong_dau_ban_quyen(img)
            img.save(file_goc, quality=95)
        elif cmd == "danhthiep":
            file_goc = tai_anh_ai("minimalist luxury dark blue and gold business card background texture, clean center, no text", 1050, 600)
            img = Image.open(file_goc).convert("RGB")
            img = ve_chu_can_giua(img, noi_dung.split("|"), mau_chu=(255, 215, 0))
            img = dong_dau_ban_quyen(img)
            img.save(file_goc, quality=95)
        elif cmd == "postcard":
            file_goc = tai_anh_ai("artistic floral watercolor greeting card background, warm soft light, clean center, no text", 1024, 1024)
            img = Image.open(file_goc).convert("RGB")
            img = ve_chu_can_giua(img, noi_dung.split("|"), mau_chu=(255, 255, 255))
            img = dong_dau_ban_quyen(img)
            img.save(file_goc, quality=95)

        if message.from_user.id == admin_id:
            with open(file_goc, "rb") as doc:
                bot.send_document(message.chat.id, doc, caption=f"👑 Bản gốc 8K của Sếp ({cmd.upper()}) - Miễn phí 0đ!")
            bot.delete_message(message.chat.id, msg_cho.message_id)
            os.remove(file_goc)
            return

        ten_khach = message.from_user.first_name or "Khách"
        don = phong_tien.tao_don_tu_dong(message.from_user.id, ten_khach, cmd, noi_dung, file_goc=file_goc)
        
        preview_img = tao_ban_xem_truoc_chong_copy(Image.open(file_goc), don["ma"])
        file_preview = f"prev_{don['ma']}.jpg"
        preview_img.save(file_preview, quality=80)

        with open(file_preview, "rb") as photo:
            bot.send_photo(
                message.chat.id,
                photo,
                caption=(
                    f"✨ *Bản xem trước {cmd.upper()}*\n"
                    f"🧾 Mã đơn: `{don['ma']}` | Phí: *{don['gia']:,}đ*\n"
                    f"🔒 Quét mã QR bên dưới để nhận ngay bản gốc 8K không dấu!"
                ),
                parse_mode="Markdown"
            )
        qr_url = phong_tien.tao_link_qr(don["gia"], don["ma"])
        bot.send_photo(message.chat.id, qr_url, caption=f"💳 Chuyển khoản *{don['gia']:,}đ* với nội dung: `THANH TOAN {don['ma']}`", parse_mode="Markdown")
        bot.delete_message(message.chat.id, msg_cho.message_id)

    except Exception as e:
        bot.edit_message_text(f"❌ Lỗi phòng vẽ: {str(e)}", message.chat.id, msg_cho.message_id)
        if file_goc and os.path.exists(file_goc):
            os.remove(file_goc)
    finally:
        if file_preview and os.path.exists(file_preview):
            os.remove(file_preview)

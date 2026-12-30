import phong_kholuu
import random
import io, requests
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

FONTS_MAP = {
    "banner": os.path.join(os.path.dirname(__file__), "fonts", "font_banner.ttf"),
    "logo": os.path.join(os.path.dirname(__file__), "fonts", "font_logo.ttf"),
    "menu": os.path.join(os.path.dirname(__file__), "fonts", "font_menu.ttf"),
    "postcard": os.path.join(os.path.dirname(__file__), "fonts", "font_logo.ttf"),
}

def lay_font(size):
    import glob
    ung_vien = [
        "arial.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    ] + glob.glob("/usr/share/fonts/**/*.ttf", recursive=True)
    for f in ung_vien:
        if f and isinstance(f, str) and os.path.exists(f):
            try:
                return ImageFont.truetype(f, size)
            except Exception:
                continue
    try:
        return ImageFont.load_default(size=size)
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

from PIL import ImageOps

last_user_media = {}

def ghep_chan_dung_ceo(bg_img, avatar_path):
    w, h = bg_img.size
    size_av = int(h * 0.34)
    av = Image.open(avatar_path).convert("RGBA")
    av = ImageOps.fit(av, (size_av, size_av), centering=(0.5, 0.5))
    
    # Tao mat na hinh tron
    mask = Image.new("L", (size_av, size_av), 0)
    d_mask = ImageDraw.Draw(mask)
    d_mask.ellipse((0, 0, size_av, size_av), fill=255)
    
    # Ve vien vang kim quanh khung tron
    border = 8
    ring_size = size_av + border * 2
    ring = Image.new("RGBA", (ring_size, ring_size), (0, 0, 0, 0))
    d_ring = ImageDraw.Draw(ring)
    d_ring.ellipse((0, 0, ring_size - 1, ring_size - 1), fill=(218, 175, 75, 255))
    ring.paste(av, (border, border), mask)
    
    bg_rgba = bg_img.convert("RGBA")
    pos_x = int(w * 0.11)
    pos_y = (h - ring_size) // 2
    bg_rgba.alpha_composite(ring, (pos_x, pos_y))
    return bg_rgba.convert("RGB")

def ve_chu_can_giua(img, lines, mau_chu=(255, 255, 255), bat_dau_y=0.24, kieu="default"):
    draw = ImageDraw.Draw(img)
    w, h = img.size
    y_cursor = int(h * bat_dau_y)
    for idx, line in enumerate(lines):
        if kieu == "logo":
            size = int(w * (0.075 if idx == 0 else 0.036))
            font = lay_font(size, kieu)
            max_w = int(w * (0.68 if idx == 0 else 0.58))
            while size > 18 and draw.textbbox((0, 0), line.strip(), font=font)[2] > max_w:
                size -= 2
                font = lay_font(size, kieu)
        elif kieu == "postcard":
            size = max(28, int(w * (0.072 if idx == 0 else 0.048)))
            font = lay_font(size, "logo" if idx == 0 else "menu")
            max_w = int(w * 0.76)
            wrapped = textwrap.wrap(line.strip(), width=24)
            for wl in wrapped:
                while size > 22 and draw.textbbox((0, 0), wl, font=font)[2] > max_w:
                    size -= 2
                    font = lay_font(size, "logo" if idx == 0 else "menu")
        elif kieu == "menu":
            size = max(24, int(w * (0.068 if idx == 0 else 0.044)))
            font = lay_font(size, kieu)
            max_w = int(w * 0.74)
            wrapped = textwrap.wrap(line.strip(), width=26)
            for wl in wrapped:
                while size > 20 and draw.textbbox((0, 0), wl, font=font)[2] > max_w:
                    size -= 2
                    font = lay_font(size, kieu)
        elif kieu == "banner":
            size = max(28, int(w * (0.075 if idx == 0 else 0.048)))
            font = lay_font(size, kieu)
            max_w = int(w * 0.86)
            wrapped = textwrap.wrap(line.strip(), width=28)
            for wl in wrapped:
                while size > 22 and draw.textbbox((0, 0), wl, font=font)[2] > max_w:
                    size -= 2
                    font = lay_font(size, kieu)
        else:
            size = max(16, w // (28 if idx == 0 else 36))
            font = lay_font(size, kieu)
        wrapped = textwrap.wrap(line.strip(), width=26)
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

def dich_sang_tieng_anh(text):
    try:
        url = "https://translate.googleapis.com"
        params = {"client": "gtx", "sl": "vi", "tl": "en", "dt": "t", "q": text}
        r = requests.get(url, params=params, timeout=10)
        if r.status_code == 200:
            data = r.json()
            return "".join([item[0] for item in data[0] if item[0]])
    except Exception:
        pass
    return text

def nang_cap_prompt(prompt_goc):
    cf_acc = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    cf_tok = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    if cf_acc and cf_tok:
        h = "https://"
        cf_url = f"{h}api.cloudflare" + f".com/client/v4/accounts/{cf_acc}/ai/run/@cf/meta/llama-3.1-8b-instruct"
        headers = {"Authorization": f"Bearer {cf_tok}"}
        payload = {
            "messages": [
                {"role": "system", "content": "You are an expert prompt writer for Flux AI image generation. Translate the Vietnamese input into a vivid, natural English visual description. Naturally include essential expected items that belong to the subject (for example: 'bàn trà' must explicitly describe a wooden tea table topped with a traditional teapot and steaming teacups, never an empty table). Translate 'mờ ảo' as 'dreamy glowing golden sunlight and soft atmospheric depth', never dark or blurry. For epic fantasy or sacred themes: 1) ONLY if a knight, paladin, or armored warrior is requested, describe ornate white-and-gold engraved plate armor, flowing capes, and holding a SINGLE ornate glowing broadsword cleanly in one hand with accurate five-fingered hands. 2) If an angel, seraph, goddess, or robed figure is requested (or robes/dresses are mentioned), NEVER add armor or weapons; instead describe majestic multi-winged celestial beauty, flowing white-and-gold silk robes, a glowing golden halo, heavenly sunbeams piercing clouds, white doves, and floating ethereal marble palaces in the background. 3) If a mermaid is requested, NEVER crop the head/face, NEVER draw 3D/CGI/movie graphics, NEVER draw split double tails, and NEVER add wings: describe unedited real-life DSLR photograph taken with Sony A7R IV, 50mm lens, natural daylight, visible skin pores, fine hair strands, and realistic water droplets. Full-body centered portrait showing the entire face and full tail inside the frame of a real Vietnamese young woman as a mermaid sitting on a wet coastal rock at the water's edge, looking directly into the camera with a gentle natural smile, wet dark hair tucked behind her ear. She wears a simple natural mother-of-pearl seashell top. Her waist transitions organically into a single heavy, realistic fish tail covered in individual wet overlapping silvery-pink scales that fade smoothly into her lower abdomen skin without any belt or seam, resting across the rock with ONE single broad translucent tail fin at the end. Real ocean waves crashing gently against dark wet rocks in the background under a natural cloudy-sunny sky, authentic candid photography, zero CGI, zero 3D render. 4) If ONLY architecture/palace/cathedral is requested without people, describe ONLY the majestic European Gothic cathedral or sacred palace architecture, grand staircases, heavenly sunbeams, and white doves with NO people. Strictly preserve historical, cultural, and geographical accuracy (e.g., European knights or paladins MUST be placed in European medieval Gothic castles, never Asian architecture). Keep the composition focused on a single cohesive main subject. Output ONLY the English prompt."},
                {"role": "user", "content": prompt_goc}
            ],
            "max_tokens": 350
        }
        try:
            r = requests.post(cf_url, headers=headers, json=payload, timeout=12)
            if r.status_code == 200:
                res = r.json().get("result", {}).get("response", "").strip().strip("\"")
                if res:
                    print("PROMPT_EN_CHUAN:", res)
                    return res
        except Exception as e:
            print("LOI_DICH_LLAMA:", e)
    p_en = dich_sang_tieng_anh(prompt_goc)
    print("PROMPT_EN_FALLBACK:", p_en)
    return p_en

def tai_anh_ai(prompt, width=768, height=768):
    import base64
    prompt_en = nang_cap_prompt(dich_sang_tieng_anh(prompt))
    cf_acc = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    cf_tok = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    hf_tok = os.environ.get("HF_TOKEN", "").strip()

    for brand, desc in [("rolls-royce", "ultra-luxury black SUV with classic boxy grille"), ("rolls royce", "ultra-luxury black SUV with classic boxy grille"), ("ferrari", "sleek red Italian supercar"), ("lamborghini", "angular exotic sports supercar")]:
        import re
        prompt_en = re.sub(brand, desc, prompt_en, flags=re.IGNORECASE)
    for vi_kw, en_kw in [("nàng tiên cá", "Award-winning cinematic fantasy portrait photograph, 85mm f/2.8 lens, golden hour sunlight, crystal-clear turquoise water, razor-sharp focus on subject. Full-body graceful portrait showing the entire face and full tail inside the frame of a breathtakingly beautiful Vietnamese young woman as an ethereal mermaid reclining gracefully on a smooth wet coastal rock beside shimmering turquoise ocean waves, looking toward the camera with an enchanting serene expression and luminous skin, long flowing wet dark hair cascading over her shoulders with delicate water droplets. She wears an intricate iridescent mother-of-pearl seashell top. Her waist transitions seamlessly and organically into a long, slender, graceful mermaid tail covered in glistening rose-gold and pearl-turquoise iridescent scales that blend naturally into her skin without any belt or seam, sweeping elegantly across the wet rock into ONE single wide, flowing, translucent gossamer tail fin catching the warm golden sunlight. Warm golden sunset glow sparkling on the ocean surface, soft atmospheric depth in the distant horizon, rich colors, ultra-detailed skin and scales, masterpiece photography, zero CGI, zero 3D render."), ("tiên cá", "Award-winning cinematic fantasy portrait photograph, 85mm f/2.8 lens, golden hour sunlight, crystal-clear turquoise water, razor-sharp focus on subject. Full-body graceful portrait showing the entire face and full tail inside the frame of a breathtakingly beautiful Vietnamese young woman as an ethereal mermaid reclining gracefully on a smooth wet coastal rock beside shimmering turquoise ocean waves, looking toward the camera with an enchanting serene expression and luminous skin, long flowing wet dark hair cascading over her shoulders with delicate water droplets. She wears an intricate iridescent mother-of-pearl seashell top. Her waist transitions seamlessly and organically into a long, slender, graceful mermaid tail covered in glistening rose-gold and pearl-turquoise iridescent scales that blend naturally into her skin without any belt or seam, sweeping elegantly across the wet rock into ONE single wide, flowing, translucent gossamer tail fin catching the warm golden sunlight. Warm golden sunset glow sparkling on the ocean surface, soft atmospheric depth in the distant horizon, rich colors, ultra-detailed skin and scales, masterpiece photography, zero CGI, zero 3D render."), ("thiên sứ", "majestic winged celestial seraph angel"), ("thiên thần", "majestic winged angel")]:
        if vi_kw in prompt_en.lower():
            prompt_en = re.sub(vi_kw, en_kw, prompt_en, flags=re.IGNORECASE)
    p_check = prompt_en.lower()
    is_human = ("business card" not in p_check and "postcard" not in p_check and "menu" not in p_check) and any(k in p_check for k in ["mermaid", "seraph", "angel", "goddess", "princess", "girl", "woman", "boy", "man", "lady", "person", "people", "portrait", "warrior", "king", "queen", "model", "human", "người", "cô gái", "chàng trai", "tiên cá", "thiên sứ", "thiên thần", "nữ thần", "công chúa", "nữ hoàng", "nhân vật"])
    anti_bug = "highly detailed sharp face, clear eyes, crisp focus, strictly two arms, two hands, five fingers per hand, natural anatomy, no extra limbs"
    if is_human:
        prompt_en = f"{prompt_en}, {anti_bug}"
    else:
        if any(w in p_check for w in ["cup", "coffee", "tea", "mug", "glass", "food", "drink", "ly", "cafe", "cà phê", "tách", "cốc"]):
            prompt_en = f"close-up commercial photography of {prompt_en}, foreground focus, crisp details, natural morning sunlight, 8k uhd, photorealistic, still life photography, flat graphic background, ultra sharp vector details"
        else:
            prompt_en = f"{prompt_en}, 8k uhd, sharp focus, highly detailed, photorealistic, still life photography, flat graphic background, ultra sharp vector details"
    img_bytes = None
    errors = []
    h = "https" + "://"

    # 1. Tang 1: Cloudflare Workers AI (Flux-1-Schnell)
    if cf_acc and cf_tok:
        try:
            url_cf = f"{h}api.cloudflare" + f".com/client/v4/accounts/{cf_acc}/ai/run/@cf/black-forest-labs/flux-1-schnell"
            headers = {"Authorization": f"Bearer {cf_tok}"}
            print("PROMPT_GUI_AI:", prompt_en)
            if "mermaid" not in prompt_en.lower() and "portrait" not in prompt_en.lower():
                prompt_en = prompt_en.rstrip(" ,.") + ", deep depth of field, sharp focus throughout, crisp background details, razor sharp, no bokeh, no blur"
            else:
                prompt_en = prompt_en.rstrip(" ,.") + ", razor sharp focus, ultra detailed, cinematic lighting, no blur"
            cf_payload = {"prompt": prompt_en, "steps": 4}
            resp = requests.post(url_cf, headers=headers, json=cf_payload, timeout=45)
            if resp.status_code == 200:
                b64_img = resp.json().get("result", {}).get("image")
                if b64_img:
                    img_bytes = base64.b64decode(b64_img)
            else:
                errors.append(f"CF({resp.status_code}): {resp.text[:80]}")
        except Exception as e:
            errors.append(f"CF_Err: {str(e)[:60]}")
    else:
        errors.append("Chua cai CLOUDFLARE_ACCOUNT_ID/TOKEN")

    # 1.5. Tang Du Phong Toc Do Cao: Hugging Face (Xoay vong HF_TOKEN, HF_TOKEN2, HF_TOKEN3)
    if not img_bytes:
        hf_tokens = [os.environ.get(k, "").strip() for k in ["HF_TOKEN", "HF_TOKEN2", "HF_TOKEN3", "HF_TOKEN1"] if os.environ.get(k, "").strip()]
        for h_idx, h_tok in enumerate(hf_tokens):
            try:
                hf_url = f"{h}router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell"
                hf_headers = {"Authorization": f"Bearer {h_tok}", "Content-Type": "application/json"}
                hf_payload = {"inputs": prompt_en, "parameters": {"width": width, "height": height, "num_inference_steps": 8}}
                resp = requests.post(hf_url, headers=hf_headers, json=hf_payload, timeout=45)
                if resp.status_code == 200 and len(resp.content) > 5000:
                    img_bytes = resp.content
                    break
                else:
                    errors.append(f"HF{h_idx+1}({resp.status_code})")
            except Exception as e:
                errors.append(f"HF{h_idx+1}_Err")

    # 2. Tang 2: Pollinations Sieu Toc (4-5s)
    # 3. Tang 3: AI Horde Du Phong (Khong ep model, GPU ranh nhan don ngay lap tuc)
    if not img_bytes:
        try:
            horde_url = f"{h}stablehorde" + ".net/api/v2/generate/async"
            horde_headers = {"apikey": "0000000000", "Content-Type": "application/json"}
            # Chuan hoa 512x512 hoac ty le chuan boi so 64 de GPU cong dong ve trong 10-15s
            w_h = 640 if width > height else (512 if width == height else 512)
            h_h = 512 if width > height else (512 if width == height else 640)
            horde_payload = {
                "prompt": prompt_en[:350],
                "params": {"width": w_h, "height": h_h, "steps": 18, "cfg_scale": 7.0, "sampler_name": "k_euler_a"},
                "r2": True, "negative_prompt": "two handles, double handles, extra parts, deformed, mutated, asymmetrical, distorted, blurry, bad anatomy, unrealistic"
            }
            r_post = requests.post(horde_url, headers=horde_headers, json=horde_payload, timeout=20)
            if r_post.status_code == 202:
                req_id = r_post.json().get("id")
                check_url = f"{h}stablehorde" + f".net/api/v2/generate/check/{req_id}"
                status_url = f"{h}stablehorde" + f".net/api/v2/generate/status/{req_id}"
                for _ in range(8):
                    time.sleep(3)
                    r_chk = requests.get(check_url, timeout=15).json()
                    if r_chk.get("done"):
                        r_st = requests.get(status_url, timeout=15).json()
                        gens = r_st.get("generations", [])
                        if gens and gens[0].get("img"):
                            img_r = requests.get(gens[0]["img"], timeout=90)
                            if img_r.status_code == 200:
                                img_bytes = img_r.content
                        break
                if not img_bytes:
                    errors.append("Horde(Timeout)")
            else:
                errors.append(f"Horde({r_post.status_code})")
        except Exception:
            errors.append("Horde_Err")

    if not img_bytes:
        try:
            import urllib.parse
            q_enc = urllib.parse.quote(prompt_en[:250])
            url_free = f"{h}image.pollinations" + f".ai/prompt/{q_enc}?width={width}&height={height}&model=turbo&seed={random.randint(1, 99999999)}"
            resp = requests.get(url_free, timeout=45)
            if resp.status_code == 200 and resp.headers.get("content-type", "").startswith("image") and len(resp.content) > 10000:
                img_bytes = resp.content
            else:
                errors.append(f"Free({resp.status_code})")
        except Exception:
            errors.append("Free_Err")

    if not img_bytes:
        raise Exception(" | ".join(errors))

    temp_file = f"goc_{int(time.time()*1000)}.jpg"
    with open(temp_file, "wb") as f:
        f.write(img_bytes)
    return temp_file

def viet_content_ai(yeu_cau):
    import urllib.parse
    cf_acc = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    cf_tok = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    system_prompt = "Ban la chuyen gia marketing thuc chien tai Viet Nam. Hay viet noi dung quang cao/ban hang/kich ban cuc ky thu hut, co emoji sinh dong va loi keu goi hanh dong chot don bang tieng Viet."

    # 00. Gemini API (Tu dong lay model moi nhat tu Key)
    gm_keys = [
        os.environ.get(k, "").strip()
        for k in ["GEMINI_API_KEY1", "GEMINI_API_KEY2", "GEMINI_API_KEY3", "GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3"]
    ]
    gm_keys = [k for k in gm_keys if k]
    gm_host = "generativelanguage" + ".googleapis.com"
    gm_errors = []
    for g_key in gm_keys:
        models_to_try = ["gemini-flash-latest", "gemini-3-flash-preview", "gemini-2.5-flash"]
        try:
            r_list = requests.get(f"https://{gm_host}/v1beta/models?key={g_key}", timeout=10)
            if r_list.status_code == 200:
                live_models = [
                    m["name"].replace("models/", "")
                    for m in r_list.json().get("models", [])
                    if "generateContent" in m.get("supportedGenerationMethods", []) and ("flash" in m.get("name", "") ) and not any(x in m.get("name", "") for x in ["lite", "tts", "image", "audio", "thinking", "exp", "001", "002", "2.0", "1.5", "embedding"])
                ]
                if live_models:
                    models_to_try = live_models[:3]
        except Exception:
            pass

        for gm_model in models_to_try:
            try:
                gm_url = f"https://{gm_host}/v1beta/models/{gm_model}:generateContent?key={g_key}"
                r_gm = requests.post(
                    gm_url,
                    json={"contents": [{"parts": [{"text": f"{system_prompt}\n\nYeu cau: {yeu_cau}"}]}], "generationConfig": {"maxOutputTokens": 2048, "temperature": 0.8}},
                    timeout=90
                )
                if r_gm.status_code == 200:
                    ans_gm = r_gm.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                    if ans_gm:
                        return ans_gm
                else:
                    gm_errors.append(f"{gm_model}({r_gm.status_code}): {r_gm.text[:90]}")
            except Exception as ex_g:
                gm_errors.append(str(ex_g)[:80])

    # 0. Groq API (Mien phi, toc do cao)
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    if groq_key:
        try:
            r_gq = requests.post(
                "https://api.groq.com/openai/v1/chat/completions://groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": yeu_cau}
                    ]
                },
                timeout=90
            )
            if r_gq.status_code == 200:
                ans_gq = r_gq.json()["choices"][0]["message"]["content"].strip()
                if ans_gq:
                    return ans_gq
        except Exception:
            pass

    # 1. Cloudflare Workers AI
    if cf_acc and cf_tok:
        try:
            u_cf = "https://api." + "https://cloudflare.com" + cf_acc + "/ai/run/@cf/meta/llama-3.1-8b-instruct"
            headers = {"Authorization": f"Bearer {cf_tok}", "Content-Type": "application/json"}
            payload = {"messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": yeu_cau}]}
            resp = requests.post(u_cf, headers=headers, json=payload, timeout=90)
            if resp.status_code == 200:
                ans = resp.json().get("result", {}).get("response", "").strip()
                if ans:
                    return ans
        except Exception:
            pass

    # 2. Hugging Face Router
    hf_tok = os.environ.get("HF_TOKEN", "").strip()
    if hf_tok:
        for m_txt in ["Qwen/Qwen2.5-7B-Instruct", "meta-llama/Llama-3.2-3B-Instruct"]:
            try:
                u_hf = "https://router." + "huggingface.co/v1/chat/completions"
                headers_t = {"Authorization": f"Bearer {hf_tok}", "Content-Type": "application/json"}
                payload_t = {"model": m_txt, "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": yeu_cau}]}
                r_hf = requests.post(u_hf, headers=headers_t, json=payload_t, timeout=90)
                if r_hf.status_code == 200:
                    ans_hf = r_hf.json()["choices"][0]["message"]["content"].strip()
                    if ans_hf:
                        return ans_hf
            except Exception:
                pass

    # 3. Pollinations Text API (Endpoint chuan OpenAI)
    for pl_model in ["openai", "mistral", "llama"]:
        try:
            r_free = requests.post(
                "https://pollinations.ai",
                json={
                    "model": pl_model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": yeu_cau}
                    ]
                },
                timeout=40
            )
            if r_free.status_code == 200:
                data_pl = r_free.json()
                ans_pl = data_pl.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                if len(ans_pl) > 20:
                    return ans_pl
        except Exception:
            pass

    loi_chi_tiet = []
    gm_all = [os.environ.get(k, "").strip() for k in ["GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3"]]
    gm_valid = [k for k in gm_all if k]
    if not gm_valid:
        loi_chi_tiet.append("Loi Gemini: " + " ; ".join(gm_errors[:2]) if gm_errors else "Khong co Key Gemini")
    else:
        try:
            r_test = requests.post(
                f"https://googleapis.com{gm_valid[0]}",
                json={"contents": [{"parts": [{"text": "Hi"}]}]},
                timeout=15
            )
            loi_chi_tiet.append(f"Gemini HTTP {r_test.status_code}: {r_test.text[:180]}")
        except Exception as ex_gm:
            loi_chi_tiet.append(f"Loi ket noi Gemini: {ex_gm}")
    raise Exception(" | ".join(loi_chi_tiet))

def xu_ly_ve(bot, message, admin_id):
    parts = message.text.split(maxsplit=1)
    cmd = parts[0].lower().split("@")[0].replace("/", "")
    noi_dung = parts[1].strip() if len(parts) > 1 else ""

    if not noi_dung:
        huong_dan = {
            "taoanh": "⚠️ Nhập mô tả ảnh. VD: `/taoanh 3D thiên sứ cánh vàng`",
            "lego": "⚠️ Nhập mô tả mô hình LEGO. VD: `/lego quán cafe Angel phong cách Lego`",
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
            try:
                raw_net = tao_anh_flux_net(noi_dung)
                file_goc = f'goc_{int(time.time()*1000)}.jpg'
                with open(file_goc, 'wb') as fg:
                    fg.write(raw_net)
            except Exception:
                file_goc = tai_anh_ai(noi_dung, 768, 768)
            if not file_goc or not isinstance(file_goc, str) or not os.path.exists(file_goc):
                raise Exception("May chu ve AI dang qua tai, vui long thu lai sau it phut!")
            img = Image.open(file_goc).convert("RGB"); _d = ImageDraw.Draw(img); _w, _h = img.size; _d.rectangle([20, 20, _w-20, _h-20], outline=(212, 175, 55), width=3); _d.rectangle([30, 30, _w-30, _h-30], outline=(212, 175, 55), width=1)
            img.save(file_goc, quality=95)
        elif cmd == "lego":
            p_lego = f"Official LEGO set photography, LEGO minifigure and brick diorama of {noi_dung}, glossy ABS plastic texture, macro studio lighting, vibrant colors, 8k"
            file_goc = tai_anh_ai(p_lego, 768, 768)
            if not file_goc or not isinstance(file_goc, str) or not os.path.exists(file_goc):
                raise Exception("May chu ve AI dang qua tai, vui long thu lai sau it phut!")
            img = Image.open(file_goc).convert("RGB")
            img.save(file_goc, quality=95)
        elif cmd == "banner":
            import re
            parts_b = [p.strip() for p in noi_dung.split("|") if p.strip()]
            ten_chinh = parts_b[0] if len(parts_b) > 0 else noi_dung.strip()
            phu_de = parts_b[1] if len(parts_b) > 1 else "ƯU ĐÃI ĐẶC BIỆT"
            yeu_cau_hinh = parts_b[2] if len(parts_b) > 2 else ""
            if not yeu_cau_hinh:
                m_hinh = re.search(r"(?:,\s*|\s+)(?:có hình|hình nền|vẽ thêm|thêm hình|kèm hình|với hình)\s+(.+)$", phu_de, flags=re.IGNORECASE)
                if m_hinh:
                    yeu_cau_hinh = m_hinh.group(1).strip()
                    phu_de = phu_de[:m_hinh.start()].strip(" ,.-")
            dong_banner = [ten_chinh.upper(), phu_de]
            if yeu_cau_hinh:
                hinh_en = dich_sang_anh(yeu_cau_hinh) if "dich_sang_anh" in globals() else yeu_cau_hinh
                p_banner = f"Vibrant commercial promotional advertising poster background featuring {hinh_en}, appetizing aesthetic composition, empty blurred background, strictly NO human, NO people, NO face, NO hands, dark warm gradient upper center area for high text contrast, no text, no letters, no watermark, 8k"
            else:
                p_banner = "Vibrant commercial promotional advertising poster background, close-up table of appetizing cafe drinks and sweet pastries with dynamic golden splashes, empty blurred cafe interior background, strictly NO human, NO people, NO face, NO hands, dark warm gradient upper center area for high text contrast, no text, no letters, no watermark, 8k"
            file_goc = tai_anh_ai(p_banner, 896, 512)
            if not file_goc or not isinstance(file_goc, str) or not os.path.exists(file_goc):
                raise Exception("May chu ve AI dang qua tai, vui long thu lai sau it phut!")
            img = Image.open(file_goc).convert("RGB")
            img = ve_chu_can_giua(img, dong_banner, mau_chu=(255, 240, 180), bat_dau_y=0.20, kieu="banner")
            img.save(file_goc, quality=95)
        elif cmd == "logo":
            parts_l = [p.strip() for p in noi_dung.split("|") if p.strip()]
            brand_name = parts_l[0] if len(parts_l) > 0 else noi_dung.strip()
            if len(parts_l) >= 3:
                tagline = parts_l[1]
                icon_raw = parts_l[2]
            elif len(parts_l) == 2:
                tagline = ""
                icon_raw = parts_l[1]
            else:
                tagline = ""
                icon_raw = "minimalist luxury emblem"
            low_ic = icon_raw.lower()
            tu_dien_icon = {
                "cánh": "pair of majestic 3D metallic golden feathered wings joined together at the center base forming a V-shape silhouette, solid wing-to-wing connection, floating isolated on solid matte black background",
                "wing": "pair of majestic 3D metallic golden feathered wings joined together at the center base forming a V-shape silhouette, solid wing-to-wing connection, floating isolated on solid matte black background",
                "vương miện": "luxury 3D royal golden crown emblem with glowing gemstones",
                "crown": "luxury 3D royal golden crown emblem with glowing gemstones",
                "rồng": "majestic 3D golden dragon emblem coiled powerfully, metallic texture",
                "sư tử": "fierce majestic 3D golden lion head emblem, royal luxury style",
                "kim cương": "brilliant 3D cut diamond emblem with sparkling light reflections",
                "cà phê": "minimalist luxury golden coffee cup with rising aromatic steam emblem",
                "cafe": "minimalist luxury golden coffee cup with rising aromatic steam emblem",
                "sen": "elegant 3D golden lotus flower emblem, serene luxury aesthetic"
            }
            matched_icon = None
            for k, v in tu_dien_icon.items():
                if k in low_ic:
                    matched_icon = v
                    break
            if matched_icon:
                icon_en = matched_icon
            else:
                try:
                    icon_en = dich_sang_tieng_anh(icon_raw) if "dich_sang_tieng_anh" else icon_raw
                except Exception:
                    icon_en = icon_raw
            ds_nen = [
                ('solid matte pitch black background', (255, 215, 110)),
                ('deep royal navy blue matte background', (255, 250, 130)),
                (' rich dark burgundy crimson matte background', (255, 215, 110)),
                ('deep emerald forest green matte background', (255, 250, 130)),
                ('clean warm ivory off-white minimalist studio background', (45, 30, 20)),
            ]
            tu_khoa_sang = ['uền trắng', 'nền kem', 'nền sáng', 'nền hồng', 'pastel', 'white', 'cream', 'light']
            co_nen_rieng = any(k in icon_raw.lower() for k in ['nền ', 'background', 'pastel'])
            if co_nen_rieng:
                bg_en = 'solid deep pitch black luxury background' if 'đen' in icon_raw.lower() else f'solid {dich_sang_tieng_anh(icon_raw)} minimalist background'
                mau_chu_logo = (35, 25, 20) if any(k in icon_raw.lower() for k in tu_khoa_sang) else (255, 215, 110)
            else:
                bg_en, mau_chu_logo = ('solid matte pitch black luxury background', (255, 215, 110))
            p_logo = f'Minimalist luxury 3D metallic sculpture of {icon_en}, centered in the upper middle, floating cleanly against {bg_en}, vast empty pure black space around and below, ultra sharp studio lighting, clean minimalist composition, strictly NO TEXT, NO LETTERS, 8k'
            file_goc = tai_anh_ai(p_logo, 768, 768)
            img = Image.open(file_goc).convert('RGB')
            tagline_fmt = f'—  {tagline.upper()}  —' if tagline else ''
            img = ve_chu_can_giua(img, [brand_name.upper(), tagline_fmt], mau_chu=mau_chu_logo, bat_dau_y=0.68, kieu='logo')
            img.save(file_goc, quality=95)
        elif cmd == "danhthiep":
            import re
            raw_dt = [p.strip() for p in noi_dung.split("|") if p.strip()]
            mo_ta_ceo, kieu_nen, thong_tin_chu = "", "", []
            for idx_p, item_p in enumerate(raw_dt):
                if idx_p >= 1 and re.match(r"^(?:nền|nen|background|màu nền)\b", item_p, flags=re.I):
                    kieu_nen = re.sub(r"^(?:nền|nen|background|màu nền)\s*", "", item_p, flags=re.I).strip()
                elif idx_p >= 1 and re.match(r"^(?:có hình|thêm hình|vẽ thêm|kèm hình|với hình|hình|logo|biểu tượng)\b", item_p, flags=re.I):
                    mo_ta_ceo = re.sub(r"^(?:có hình|thêm hình|vẽ thêm|kèm hình|với hình|hình|logo|biểu tượng)\s*", "", item_p, flags=re.I).strip()
                elif len(thong_tin_chu) < 3:
                    thong_tin_chu.append(item_p)
                elif not mo_ta_ceo:
                    mo_ta_ceo = item_p
                elif not kieu_nen:
                    kieu_nen = item_p

            if thong_tin_chu:
                thong_tin_chu[0] = thong_tin_chu[0].upper()

            kn_low = kieu_nen.lower()
            if any(k in kn_low for k in ["trang", "trắng", "spa", "hoa", "kem", "sáng"]):
                c1, c2 = (252, 249, 242), (235, 226, 210)
                mau_chu_dt, mau_vien = (55, 38, 12), (185, 140, 40)
            elif any(k in kn_low for k in ["xanh", "navy", "congnghe", "công nghệ"]):
                c1, c2 = (12, 26, 52), (6, 14, 30)
                mau_chu_dt, mau_vien = (235, 245, 255), (212, 175, 55)
            elif any(k in kn_low for k in ["go", "gỗ", "cafe", "nau", "nâu"]):
                c1, c2 = (48, 30, 18), (28, 16, 8)
                mau_chu_dt, mau_vien = (255, 235, 190), (212, 175, 55)
            elif any(k in kn_low for k in ["do", "đỏ", "mayman", "may mắn", "tet", "tết"]):
                c1, c2 = (95, 12, 18), (48, 4, 8)
                mau_chu_dt, mau_vien = (255, 225, 135), (230, 190, 70)
            else:
                c1, c2 = (26, 26, 30), (10, 10, 12)
                mau_chu_dt, mau_vien = (255, 222, 130), (212, 175, 55)

            w, h = 1024, 576
            img = Image.new("RGB", (w, h), c1)
            draw = ImageDraw.Draw(img)
            for y in range(h):
                r = int(c1[0] + (c2[0] - c1[0]) * y / h)
                g = int(c1[1] + (c2[1] - c1[1]) * y / h)
                b = int(c1[2] + (c2[2] - c1[2]) * y / h)
                draw.line([(0, y), (w, y)], fill=(r, g, b))

            draw.polygon([(0, 0), (int(w * 0.38), 0), (int(w * 0.28), h), (0, h)], fill=(max(0, c2[0]-6), max(0, c2[1]-6), max(0, c2[2]-6)))
            draw.line([(int(w * 0.38), 0), (int(w * 0.28), h)], fill=mau_vien, width=4)
            draw.line([(int(w * 0.39), 0), (int(w * 0.29), h)], fill=mau_vien, width=1)
            draw.rectangle([22, 22, w - 22, h - 22], outline=mau_vien, width=3)
            draw.rectangle([32, 32, w - 32, h - 32], outline=mau_vien, width=1)

            fid = None
            if message.reply_to_message and (message.reply_to_message.photo or message.reply_to_message.document):
                fid = message.reply_to_message.photo[-1].file_id if message.reply_to_message.photo else message.reply_to_message.document.file_id
        elif not mo_ta_ceo and message.chat.id in last_user_media:
            fid = last_user_media[message.chat.id]

            av_tmp = None
            try:
                if fid:
                    f_info = bot.get_file(fid)
                    downloaded = bot.download_file(f_info.file_path)
                    av_tmp = f"/tmp/av_{message.chat.id}.jpg"
                    if av_tmp and isinstance(av_tmp, str):
                        with open(av_tmp, "wb") as fav:
                            fav.write(downloaded)
                    img = ghep_chan_dung_ceo(img, av_tmp)
                    draw = ImageDraw.Draw(img)
                elif mo_ta_ceo:
                    hinh_en = dich_sang_tieng_anh(mo_ta_ceo)
                    p_icon = f"Detailed 3D luxury golden metallic relief sculpture of {hinh_en}, isolated on pure pitch black background, centered, no text, no signature, no watermark, ultra sharp, 8k"
                    try:
                        av_tmp = tai_anh_ai(p_icon, 512, 512)
                    except Exception:
                        av_tmp = None
                    if isinstance(av_tmp, str) and (isinstance(av_tmp, str) and os.path.exists(av_tmp)):
                        ic = Image.open(av_tmp).convert("RGB").resize((250, 250))
                        ic_rgba = ic.convert("RGBA")
                        px = ic_rgba.load()
                        for iy in range(250):
                            for ix in range(250):
                                rr, gg, bb, _ = px[ix, iy]
                                lum = max(rr, gg, bb)
                                px[ix, iy] = (rr, gg, bb, 0 if lum < 45 else min(255, int((lum - 45) * 2.2)))
                        img.paste(ic_rgba, (58, (h - 250) // 2), ic_rgba)
                        draw = ImageDraw.Draw(img)

                cac_dong, tong_h = [], 0
                has_left = bool(fid or mo_ta_ceo)
                wrap_w = 22 if has_left else 34
                for idx, line in enumerate(thong_tin_chu):
                    sz = max(26, w // (16 if idx == 0 else 26))
                    ft = lay_font(sz)
                    for wl in textwrap.wrap(line, width=wrap_w):
                        bb = draw.textbbox((0, 0), wl, font=ft)
                        tw, th = bb[2] - bb[0], bb[3] - bb[1]
                        cac_dong.append((wl, ft, tw, th, idx == 0))
                        tong_h += th + 20
                if cac_dong:
                    tong_h -= 20

                y_cur = max(55, (h - tong_h) // 2)
                x_start = int(w * 0.42) if has_left else 50
                x_width = int(w * 0.52) if has_left else (w - 100)

                for wl, ft, tw, th, is_t in cac_dong:
                    x_pos = x_start + max(0, (x_width - tw) // 2)
                    if c1[0] < 128:
                        draw.text((x_pos + 2, y_cur + 2), wl, font=ft, fill=(0, 0, 0))
                    draw.text((x_pos, y_cur), wl, font=ft, fill=mau_chu_dt)
                    if is_t:
                        line_y = y_cur + th + 8
                        draw.line([(x_start + int(x_width * 0.2), line_y), (x_start + int(x_width * 0.8), line_y)], fill=mau_vien, width=2)
                        y_cur += 10
                    y_cur += th + 20
            finally:
                if isinstance(av_tmp, str) and (isinstance(av_tmp, str) and os.path.exists(av_tmp)):
                    os.remove(av_tmp)

            file_goc = f"/tmp/dt_{message.chat.id}_{int(time.time())}.jpg"
            img = dong_dau_ban_quyen(img)
            img.save(file_goc, quality=95)
        elif cmd == "postcard":
            import re
            raw_p = [p.strip() for p in noi_dung.split("|") if p.strip()]
            yeu_cau_hinh = ""
            dong_thiep = []
            for idx_p, item_p in enumerate(raw_p):
                if idx_p > 0 and re.match(r"^(?:có hình|hình nền|vẽ thêm|thêm hình|kèm hình|với hình|minh họa|nền)\b", item_p, flags=re.IGNORECASE):
                    yeu_cau_hinh = re.sub(r"^(?:có hình|hình nền|vẽ thêm|thêm hình|kèm hình|với hình|minh họa|nền)\s*", "", item_p, flags=re.IGNORECASE).strip()
                    continue
                m_inline = re.search(r"(?:,\s*|\s+)(?:có hình|hình nền|vẽ thêm|thêm hình|kèm hình|với hình|nền)\s+(.+)$", item_p, flags=re.IGNORECASE)
                if m_inline:
                    yeu_cau_hinh = m_inline.group(1).strip()
                    item_p = item_p[:m_inline.start()].strip(" ,.-")
                if item_p:
                    dong_thiep.append(item_p)
            if not dong_thiep:
                dong_thiep = ["CHÚC MỪNG", "Vạn Sự Như Ý"]
            dong_thiep[0] = dong_thiep[0].upper()
            chu_de_full = " ".join(dong_thiep)
            if yeu_cau_hinh:
                chu_de_en = dich_sang_anh(yeu_cau_hinh) if "dich_sang_anh" in globals() else yeu_cau_hinh
            else:
                chu_de_en = dich_sang_anh(chu_de_full) if "dich_sang_anh" in globals() else chu_de_full
            p_card = f"Artistic elegant greeting card background themed around {chu_de_en}, decorative floral and festive motifs arranged at the borders and corners, spacious clean dark-tinted center area for high text contrast, strictly NO human, NO people, no text, no letters, no watermark, 8k"
            file_goc = tai_anh_ai(p_card, 768, 768)
            if not file_goc or not isinstance(file_goc, str) or not os.path.exists(file_goc):
                raise Exception("May chu ve AI dang qua tai, vui long thu lai sau it phut!")
            img = Image.open(file_goc).convert("RGB")
            img = ve_chu_can_giua(img, dong_thiep, mau_chu=(255, 223, 128), bat_dau_y=0.38, kieu="postcard")
            img.save(file_goc, quality=95)
        elif cmd == "menu":
            import re
            raw_m = [p.strip() for p in noi_dung.split("|") if p.strip()]
            yeu_cau_hinh = ""
            dong_menu = []
            for idx_m, item_m in enumerate(raw_m):
                if idx_m > 0 and re.match(r"^(?:có hình|hình nền|vẽ thêm|thêm hình|kèm hình|với hình|minh họa)\b", item_m, flags=re.IGNORECASE):
                    yeu_cau_hinh = re.sub(r"^(?:có hình|hình nền|vẽ thêm|thêm hình|kèm hình|với hình|minh họa)\s*", "", item_m, flags=re.IGNORECASE).strip()
                    continue
                m_inline = re.search(r"(?:,\s*|\s+)(?:có hình|hình nền|vẽ thêm|thêm hình|kèm hình|với hình)\s+(.+)$", item_m, flags=re.IGNORECASE)
                if m_inline:
                    yeu_cau_hinh = m_inline.group(1).strip()
                    item_m = item_m[:m_inline.start()].strip(" ,.-")
                if item_m:
                    dong_menu.append(item_m)
            if dong_menu:
                dong_menu[0] = f"- {dong_menu[0].upper()} -"
            if not yeu_cau_hinh and len(dong_menu) > 1:
                mon_clean = [re.sub(r"\d+[kKđĐdD.,]*", "", x).strip() for x in dong_menu[1:4]]
                yeu_cau_hinh = ", ".join([x for x in mon_clean if x])
            hinh_en = dich_sang_anh(yeu_cau_hinh) if (yeu_cau_hinh and "dich_sang_anh" in globals()) else (yeu_cau_hinh or "appetizing cafe drinks and pastries")
            p_menu = f"Luxury minimalist cream and gold menu poster frame background, spacious clean dark-tinted center area for menu text, aesthetic illustrations of {hinh_en} arranged artistically at the bottom border and corners, strictly NO human, NO people, no text, no letters, 8k"
            file_goc = tai_anh_ai(p_menu, 768, 1024)
            if not file_goc or not isinstance(file_goc, str) or not os.path.exists(file_goc):
                raise Exception("May chu ve AI dang qua tai, vui long thu lai sau it phut!")
            img = Image.open(file_goc).convert("RGB")
            img = ve_chu_can_giua(img, dong_menu, mau_chu=(255, 248, 225), bat_dau_y=0.20, kieu="menu")
            img.save(file_goc, quality=95)
        phong_kholuu.tu_dong_luu_san_pham(bot, admin_id, message.from_user, cmd, noi_dung, file_goc, la_video=False)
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
        qr_caption = (
            f"💳 *THÔNG TIN THANH TOÁN ĐƠN {don['ma']}*\n"
            f"🏦 Ngân hàng: `{phong_tien.NGAN_HANG}`\n"
            f"🔢 Số TK: `{phong_tien.SO_TAI_KHOAN}`\n"
            f"👤 Chủ TK: `{phong_tien.TEN_CHU_TK}`\n"
            f"💰 Số tiền: *{don['gia']:,}đ*\n"
            f"📝 Nội dung: `THANH TOAN {don['ma']}`"
        )
        qr_bio = None
        try:
            r_qr = requests.get(qr_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
            if r_qr.status_code == 200 and len(r_qr.content) > 1000 and r_qr.content[:4] in (b"\x89PNG", b"\xff\xd8\xff\xe0", b"\xff\xd8\xff\xe1"):
                qr_bio = io.BytesIO(r_qr.content)
        except Exception:
            pass
        if qr_bio is None:
            import qrcode
            def _crc16(data_bytes):
                crc = 0xFFFF
                for b in data_bytes:
                    crc ^= (b << 8)
                    for _ in range(8):
                        crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else (crc << 1) & 0xFFFF
                return f"{crc:04X}"
            stk = str(phong_tien.SO_TAI_KHOAN)
            amt = str(int(don["gia"]))
            nd = f"THANH TOAN {don['ma']}"
            b_info = f"000697042501{len(stk):02d}{stk}"
            m_acc = f"0010A00000072701{len(b_info):02d}{b_info}0208QRIBFTTA"
            add_f = f"08{len(nd):02d}{nd}"
            raw_qr = f"00020101021238{len(m_acc):02d}{m_acc}530370454{len(amt):02d}{amt}5802VN62{len(add_f):02d}{add_f}6304"
            vietqr_str = raw_qr + _crc16(raw_qr.encode("utf-8"))
            qr_img = qrcode.make(vietqr_str)
            qr_bio = io.BytesIO()
            qr_img.save(qr_bio, format="PNG")
            qr_bio.seek(0)
        qr_bio.name = f"qr_{don['ma']}.png"
        bot.send_photo(message.chat.id, qr_bio, caption=qr_caption, parse_mode="Markdown")
        bot.delete_message(message.chat.id, msg_cho.message_id)

    except Exception as e:
        bot.edit_message_text(f"❌ Lỗi phòng vẽ: {str(e)}", message.chat.id, msg_cho.message_id)
        if file_goc and (isinstance(file_goc, str) and os.path.exists(file_goc)):
            os.remove(file_goc)
    finally:
        if file_preview and (isinstance(file_preview, str) and os.path.exists(file_preview)):
            os.remove(file_preview)

def xu_ly_content(bot, message, admin_id):
    raw_txt = message.text.strip()
    cmd_used = raw_txt.split()[0].lower() if raw_txt else ""
    is_script_mode = any(k in cmd_used for k in ["kichban", "reels"])
    parts = raw_txt.split(maxsplit=1)
    noi_dung = parts[1].strip() if len(parts) > 1 else ""
    if not noi_dung:
        if is_script_mode:
            return bot.reply_to(message, "🎬 Nhập chủ đề video muốn lên kịch bản. VD: `/kichban Review son dưỡng môi cho nữ văn phòng`", parse_mode="Markdown")
        return bot.reply_to(message, "⚠️ Nhập sản phẩm/ý tưởng muốn viết bài. VD: `/content Viết bài quảng cáo quán cafe mới khai trương`", parse_mode="Markdown")
    if is_script_mode or any(k in noi_dung.lower() for k in ["kịch bản", "kich ban", "tiktok", "reels", "shorts"]):
        noi_dung = (
            f"Hãy đóng vai Đạo diễn Video ngắn (TikTok/Reels/Shorts) triệu view. "
            f"Viết kịch bản video chi tiết (thời lượng 30-45 giây) cho chủ đề: '{noi_dung}'.\n"
            f"Bắt buộc trình bày rõ ràng theo 4 phần:\n"
            f"1. 🎯 HOOK (0-3s): Câu mở đầu gây tò mò cực mạnh giữ chân người xem.\n"
            f"2. 🎬 PHÂN CẢNH & LỜI THOẠI (3-35s): Chia làm 3-4 cảnh, mỗi cảnh ghi rõ [Góc quay/Hành động] + [Lời thoại Voice-over tự nhiên].\n"
            f"3. 🔥 KÊU GỌI HÀNH ĐỘNG (CTA 35-45s): Chốt đơn hoặc kêu gọi tương tác.\n"
            f"4. 🤖 BỘ PROMPT TẠO ẢNH/VIDEO AI (Tiếng Anh): Viết sẵn 3-4 câu lệnh tiếng Anh chuẩn điện ảnh (cinematic lighting, 8k, smooth camera movement) tương ứng từng cảnh để dùng cho Kling/Runway/Sora hoặc lệnh /taoanh."
        )

    msg_cho = bot.reply_to(message, "✍️ Đang khởi tạo ý tưởng và viết content chuyên nghiệp...")
    file_goc = None
    try:
        bai_viet = viet_content_ai(noi_dung)
        if message.from_user.id == admin_id:
            bot.delete_message(message.chat.id, msg_cho.message_id)
            return bot.send_message(message.chat.id, f"👑 Bản Content gốc của Sếp - Miễn phí 0đ!\n\n{bai_viet}")

        ten_khach = message.from_user.first_name or "Khách"
        file_goc = f"content_{message.chat.id}_{message.message_id}.txt"
        with open(file_goc, "w", encoding="utf-8") as f:
            f.write(bai_viet)

        don = phong_tien.tao_don_tu_dong(message.from_user.id, ten_khach, "content", noi_dung, file_goc=file_goc)
        ban_xem_truoc = bai_viet[:180].strip() + "..."
        bot.send_message(
            message.chat.id,
            f"✍️ *Bản xem trước CONTENT*\n"
            f"🧾 Mã đơn: `{don['ma']}` | Phí: *{don['gia']:,}đ*\n\n"
            f"_{ban_xem_truoc}_\n\n"
            f"🔒 Quét mã QR bên dưới để nhận toàn bộ bài viết đầy đủ!",
            parse_mode="Markdown"
        )
        qr_url = phong_tien.tao_link_qr(don["gia"], don["ma"])
        bot.send_photo(message.chat.id, io.BytesIO(requests.get(qr_url, timeout=15).content), caption=f"💳 Chuyển khoản *{don['gia']:,}đ* với nội dung: `THANH TOAN {don['ma']}`", parse_mode="Markdown")
        bot.delete_message(message.chat.id, msg_cho.message_id)
    except Exception as e:
        bot.edit_message_text(f"❌ Lỗi viết content: {str(e)}", message.chat.id, msg_cho.message_id)
        if file_goc and (isinstance(file_goc, str) and os.path.exists(file_goc)):
            os.remove(file_goc)



def tao_anh_flux_net(prompt):
    import base64
    from PIL import Image
    prompt_en = " ".join(str(nang_cap_prompt(prompt)).split())[:400]
    full_p = f"{prompt_en}, masterpiece, ultra detailed, vibrant studio lighting, sharp focus, edge to edge full bleed composition, no black borders, no vignette, no frame, 8k resolution"
    cf_acc = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    cf_tok = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    if cf_acc and cf_tok:
        h = "https://"
        cf_url = f"https://cloudflare.com{cf_acc}/ai/run/@cf/black-forest-labs/flux-1-schnell"
        r = requests.post(cf_url, headers={"Authorization": f"Bearer {cf_tok}"}, json={"prompt": full_p, "steps": 4}, timeout=45)
        if r.status_code == 200 and r.json().get("result", {}).get("image"):
            raw = base64.b64decode(r.json()["result"]["image"])
            im = Image.open(io.BytesIO(raw)).convert("RGB").resize((1024, 1024), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=95)
            return buf.getvalue()
    raise Exception("Khong tao duoc anh net")

def tao_video_ai(prompt):
    prompt_en = nang_cap_prompt(prompt)
    errors = []

    # TANG 1A: Xoay vong 4 Key Hugging Face (Mien phi 100% - Video chuyen dong thuc)
    hf_keys = [os.environ.get(k, "").strip() for k in ["HF_TOKEN", "HF_TOKEN1", "HF_TOKEN2", "HF_TOKEN3"]]
    hf_keys = [k for k in hf_keys if k]
    hf_domain = "https://router." + "huggingface.co/hf-inference/models/"
    hf_models = ["Wan-AI/Wan2.1-T2V-1.3B", "ali-vilab/text-to-video-ms-1.7b"]

    for idx_k, tk in enumerate(hf_keys):
        for md in hf_models:
            try:
                r_hf = requests.post(
                    hf_domain + md,
                    headers={"Authorization": f"Bearer {tk}", "Content-Type": "application/json"},
                    json={"inputs": prompt_en},
                    timeout=90
                )
                if r_hf.status_code == 200 and len(r_hf.content) > 15000 and r_hf.content[:1] != b"{":
                    return r_hf.content
                errors.append(f"HF{idx_k}({r_hf.status_code})")
            except Exception as e_hf:
                errors.append(f"HF{idx_k}_err({e_hf})")

    # TANG 1B: Du phong Fal.ai LTX-Video chuyen dong sieu muot (qua FAL_KEY)
    fal_key = os.environ.get("FAL_KEY", "").strip()
    if fal_key:
        try:
            fal_ep = "https://fal." + "run/fal-ai/ltx-video"
            r_fal = requests.post(
                fal_ep,
                headers={"Authorization": f"Key {fal_key}", "Content-Type": "application/json"},
                json={"prompt": prompt_en, "num_frames": 97, "frame_rate": 24},
                timeout=110
            )
            if r_fal.status_code == 200:
                v_url = r_fal.json().get("video", {}).get("url")
                if v_url:
                    v_bin = requests.get(v_url, timeout=45).content
                    if len(v_bin) > 15000:
                        return v_bin
            errors.append(f"FAL({r_fal.status_code})")
        except Exception as e_fal:
            errors.append(f"FAL_err({e_fal})")

    # TANG 2: Luoi an toan vo han 0d (Goi truc tiep Cloudflare chuan JSON -> Video Zoom 9 giay)
    try:
        import imageio.v2 as imageio
        import numpy as np
        import base64
        from PIL import Image
        cf_acc = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
        cf_tok = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
        if not cf_acc or not cf_tok:
            raise Exception("Thieu CLOUDFLARE_ACCOUNT_ID hoac CLOUDFLARE_API_TOKEN")
        h = "https://"
        cf_url = f"{h}api.cloudflare" + f".com/client/v4/accounts/{cf_acc}/ai/run/@cf/black-forest-labs/flux-1-schnell"
        cf_headers = {"Authorization": f"Bearer {cf_tok}", "Content-Type": "application/json"}
        clean_p = " ".join(str(prompt_en).split())[:350]
        scene_beats = [
            f"{clean_p}, wide establishing cinematic shot, bright vivid lighting, full frame, no borders, 8k",
            f"{clean_p}, dynamic medium action shot, sharp focus, vibrant colors, full frame, 8k",
            f"{clean_p}, dramatic close-up shot, studio lighting, ultra detailed, full frame, 8k"
        ]
        imgs = []
        for idx_s, beat_p in enumerate(scene_beats):
            r_cf = requests.post(cf_url, headers=cf_headers, json={"prompt": beat_p, "steps": 6}, timeout=50)
            if r_cf.status_code != 200:
                raise Exception(f"CF({r_cf.status_code}): {r_cf.text[:120]}")
            b64_img = r_cf.json().get("result", {}).get("image")
            if not b64_img:
                raise Exception("CF khong tra ve anh")
            im_s = Image.open(io.BytesIO(base64.b64decode(b64_img))).convert("RGB").resize((768, 768), Image.Resampling.LANCZOS)
            imgs.append(im_s)
        tmp_mp4 = f"tmp_slide_{random.randint(10000,99999)}.mp4"
        writer = imageio.get_writer(tmp_mp4, fps=24, codec="libx264", quality=7)
        fade = 12
        total_f = 60
        for i in range(len(imgs)):
            im_curr = imgs[i]
            im_next = imgs[i + 1] if i < len(imgs) - 1 else None
            start_f = fade if i > 0 else 0
            for f_idx in range(start_f, total_f):
                p = f_idx / float(total_f - 1)
                sc1 = (1.0 + 0.15 * p) if i % 2 == 0 else (1.15 - 0.15 * p)
                nw1, nh1 = 768.0 / sc1, 768.0 / sc1
                l1, t1 = (768.0 - nw1) / 2.0, (768.0 - nh1) / 2.0
                fr1 = im_curr.crop((l1, t1, l1 + nw1, t1 + nh1)).resize((768, 768), Image.Resampling.BICUBIC)
                if im_next is not None and f_idx >= total_f - fade:
                    k = f_idx - (total_f - fade)
                    alpha = k / float(fade)
                    p2 = k / float(total_f - 1)
                    sc2 = (1.0 + 0.15 * p2) if (i + 1) % 2 == 0 else (1.15 - 0.15 * p2)
                    nw2, nh2 = 768.0 / sc2, 768.0 / sc2
                    l2, t2 = (768.0 - nw2) / 2.0, (768.0 - nh2) / 2.0
                    fr2 = im_next.crop((l2, t2, l2 + nw2, t2 + nh2)).resize((768, 768), Image.Resampling.BICUBIC)
                    fr1 = Image.blend(fr1, fr2, alpha)
                writer.append_data(np.array(fr1, dtype=np.uint8))
        writer.close()
        with open(tmp_mp4, "rb") as vf:
            vid_data = vf.read()
        if os.path.exists(tmp_mp4):
            os.remove(tmp_mp4)
        return vid_data
    except Exception as e3:
        raise Exception("Loi video: " + " | ".join(errors) + f" | CF_Slide({e3})")

def xu_ly_video(bot, message, admin_id):
    parts = message.text.split(maxsplit=1)
    noi_dung = parts[1].strip() if len(parts) > 1 else ""
    if not noi_dung:
        return bot.reply_to(message, "⚠️ Nhập mô tả video muốn tạo. VD: `/taovideo chiếc xe siêu sang chạy dưới bầu trời đầy sao`", parse_mode="Markdown")
    msg_cho = bot.reply_to(message, "🎬 Đang gửi lệnh sang máy chủ GPU tạo video (mất khoảng 30-60s), Sếp đợi chút nhé...")
    file_goc = None
    try:
        vid_bytes = tao_video_ai(noi_dung)
        file_goc = f"vid_{message.chat.id}_{message.message_id}.mp4"
        with open(file_goc, "wb") as f:
            f.write(vid_bytes)
        phong_kholuu.tu_dong_luu_san_pham(bot, admin_id, message.from_user, "taovideo", noi_dung, file_goc, la_video=True)
        if message.from_user.id == admin_id:
            bot.delete_message(message.chat.id, msg_cho.message_id)
            with open(file_goc, "rb") as vf:
                return bot.send_video(message.chat.id, vf, caption="👑 Bản Video AI gốc của Sếp (TAOVIDEO) - Miễn phí 0đ!")
        ten_khach = message.from_user.first_name or "Khách"
        don = phong_tien.tao_don_tu_dong(message.from_user.id, ten_khach, "taovideo", noi_dung, file_goc=file_goc)
        bot.send_message(
            message.chat.id,
            f"🎬 *Đơn tạo Video AI thành công*\n"
            f"🔖 Mã đơn: `{don["ma"]}` | Phí: *{don["gia"]:,}đ*\n"
            f"💳 Quét mã QR bên dưới để nhận video bản gốc sắc nét!",
            parse_mode="Markdown"
        )
        qr_url = phong_tien.tao_link_qr(don["gia"], don["ma"])
        bot.send_photo(message.chat.id, io.BytesIO(requests.get(qr_url, timeout=15).content), caption=f"💳 Chuyển khoản *{don["gia"]:,}đ* với nội dung: `THANH TOAN {don["ma"]}`", parse_mode="Markdown")
        bot.delete_message(message.chat.id, msg_cho.message_id)
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        bot.edit_message_text(f"❌ Lỗi video: {str(e)}\n{tb[-300:]}", message.chat.id, msg_cho.message_id)
    finally:
        if file_goc and (isinstance(file_goc, str) and os.path.exists(file_goc)):
            os.remove(file_goc)

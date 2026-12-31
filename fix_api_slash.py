import py_compile

with open("auth_lock.py", "r", encoding="utf-8") as f:
    txt = f.read()

# 1. Sua loi 2 dau gach cheo //api/mode -> /api/mode
assert '"//api/mode"' in txt, "Khong tim thay //api/mode"
txt = txt.replace('"//api/mode"', '"/api/mode"')

# 2. Hien thi dung trang thai DA DUNG khi bam nut Ban & Dung
old_badge_logic = '''      bd.style.color = "#38bdf8";
      bd.innerText = "🚀 ĐANG CHẠY MÔ PHỎNG";
    }'''

new_badge_logic = '''      if(j.auto_buy === false){
        bd.style.color = "#ef4444";
        bd.innerText = "🛑 ĐÃ DỪNG TỰ ĐỘNG";
      } else {
        bd.style.color = "#38bdf8";
        bd.innerText = "🚀 ĐANG CHẠY MÔ PHỎNG";
      }
    }'''

if old_badge_logic in txt:
    txt = txt.replace(old_badge_logic, new_badge_logic, 1)

with open("auth_lock.py", "w", encoding="utf-8") as f:
    f.write(txt)

py_compile.compile("auth_lock.py", doraise=True)
print("DA SUA LOI //api/mode -> /api/mode THANH CONG!")

import py_compile

with open("auth_lock.py", "r", encoding="utf-8") as f:
    txt = f.read()

# Sua chuoi bi xuong dong o cuoi file auth_lock.py
bad_tail = '''    if "
</body>" in html:'''
good_tail = '''    if "</body>" in html:'''

if bad_tail in txt:
    txt = txt.replace(bad_tail, good_tail)

# Sua tat ca cac cho bi xuong dong giua chuoi "</body>"
txt = txt.replace('"\n</body>"', '"</body>"')

with open("auth_lock.py", "w", encoding="utf-8") as f:
    f.write(txt)

py_compile.compile("auth_lock.py", doraise=True)
print("SUA LOI XUONG DONG & BIEN DICH SACH 100%!")

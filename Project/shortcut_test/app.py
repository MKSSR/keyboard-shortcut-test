from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3, random
from pathlib import Path
from extra_questions import NETWORK_QUESTIONS, CYBER_QUESTIONS, HARDWARE_QUESTIONS

app = Flask(__name__)
app.secret_key = "keyboard-shortcut-test-local-session-key"
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "quiz.db"
QUESTIONS_PER_ROUND = 10

# คลัง Keyboard Shortcut เดิม
SAMPLE_QUESTIONS = [
    ("คัดลอก (Copy) ใช้ปุ่มใด?", "Ctrl+X", "Ctrl+C", "Ctrl+V", "Ctrl+Z", "B"),
    ("วาง (Paste) ใช้ปุ่มใด?", "Ctrl+V", "Ctrl+P", "Ctrl+S", "Ctrl+A", "A"),
    ("ตัด (Cut) ใช้ปุ่มใด?", "Ctrl+C", "Ctrl+V", "Ctrl+X", "Ctrl+Z", "C"),
    ("ย้อนกลับการกระทำ (Undo) ใช้ปุ่มใด?", "Ctrl+Y", "Ctrl+R", "Ctrl+Z", "Ctrl+D", "C"),
    ("ทำซ้ำการกระทำ (Redo) ในโปรแกรมส่วนใหญ่ใช้ปุ่มใด?", "Ctrl+Z", "Ctrl+Y", "Ctrl+X", "Ctrl+P", "B"),
    ("บันทึกไฟล์ (Save) ใช้ปุ่มใด?", "Ctrl+F", "Ctrl+N", "Ctrl+W", "Ctrl+S", "D"),
    ("เลือกทั้งหมด (Select All) ใช้ปุ่มใด?", "Ctrl+A", "Ctrl+L", "Ctrl+E", "Ctrl+T", "A"),
    ("ค้นหาข้อความ (Find) ใช้ปุ่มใด?", "Ctrl+H", "Ctrl+G", "Ctrl+F", "Ctrl+J", "C"),
    ("เปิดไฟล์ (Open) ใช้ปุ่มใด?", "Ctrl+N", "Ctrl+O", "Ctrl+M", "Ctrl+W", "B"),
    ("สร้างเอกสารหรือหน้าต่างใหม่ (New) ใช้ปุ่มใด?", "Ctrl+N", "Ctrl+O", "Ctrl+P", "Ctrl+Q", "A"),
    ("สั่งพิมพ์เอกสาร (Print) ใช้ปุ่มใด?", "Ctrl+I", "Ctrl+T", "Ctrl+P", "Ctrl+E", "C"),
    ("ปิดหน้าต่างโปรแกรมปัจจุบันใน Windows ใช้ปุ่มใด?", "Alt+F4", "Alt+Tab", "Ctrl+Esc", "Win+D", "A"),
    ("สลับระหว่างหน้าต่างที่เปิดอยู่ ใช้ปุ่มใด?", "Win+L", "Alt+Tab", "Ctrl+Tab", "Win+R", "B"),
    ("เปิดเมนู Start ใช้ปุ่มใด?", "Ctrl+Esc หรือปุ่ม Windows", "Alt+F4", "Ctrl+Alt+Del", "Win+E", "A"),
    ("เปิด File Explorer ใน Windows ใช้ปุ่มใด?", "Win+R", "Win+E", "Win+D", "Win+I", "B"),
    ("ล็อกหน้าจอ Windows ใช้ปุ่มใด?", "Win+L", "Win+P", "Win+K", "Win+M", "A"),
    ("เปิดหน้าต่าง Run ใช้ปุ่มใด?", "Win+E", "Win+I", "Win+R", "Win+X", "C"),
    ("แสดงเดสก์ท็อปอย่างรวดเร็ว ใช้ปุ่มใด?", "Win+D", "Win+E", "Win+L", "Win+Tab", "A"),
    ("เปิด Settings ใน Windows ใช้ปุ่มใด?", "Win+S", "Win+I", "Win+R", "Win+P", "B"),
    ("เปิด Task Manager โดยตรง ใช้ปุ่มใด?", "Ctrl+Shift+Esc", "Alt+F4", "Win+D", "Ctrl+P", "A"),
    ("จับภาพหน้าจอทั้งจอไปยังคลิปบอร์ด ใช้ปุ่มใด?", "Alt+F4", "PrtScn", "Ctrl+P", "Win+L", "B"),
    ("จับภาพหน้าจอบางส่วนด้วย Snipping Tool ใช้ปุ่มใดใน Windows รุ่นใหม่?", "Win+Shift+S", "Ctrl+Shift+S", "Alt+Shift+S", "Win+S", "A"),
    ("เปิดแท็บใหม่ในเว็บเบราว์เซอร์ ใช้ปุ่มใด?", "Ctrl+W", "Ctrl+T", "Ctrl+N", "Ctrl+Tab", "B"),
    ("ปิดแท็บปัจจุบันในเว็บเบราว์เซอร์ ใช้ปุ่มใด?", "Ctrl+T", "Ctrl+N", "Ctrl+W", "Ctrl+R", "C"),
    ("เปิดแท็บที่เพิ่งปิดไปอีกครั้งในเบราว์เซอร์ ใช้ปุ่มใด?", "Ctrl+Shift+T", "Ctrl+Alt+T", "Ctrl+Shift+N", "Alt+T", "A"),
    ("รีเฟรชหน้าเว็บ ใช้ปุ่มใด?", "Ctrl+F", "Ctrl+R หรือ F5", "Ctrl+W", "Alt+Left", "B"),
    ("เปิดประวัติการเข้าชมในเบราว์เซอร์ ใช้ปุ่มใด?", "Ctrl+H", "Ctrl+J", "Ctrl+D", "Ctrl+K", "A"),
    ("เปิดรายการดาวน์โหลดในเบราว์เซอร์ Chrome ใช้ปุ่มใด?", "Ctrl+H", "Ctrl+J", "Ctrl+M", "Ctrl+U", "B"),
    ("เพิ่มหน้าเว็บไว้ในบุ๊กมาร์ก ใช้ปุ่มใดใน Chrome?", "Ctrl+B", "Ctrl+D", "Ctrl+M", "Ctrl+K", "B"),
    ("ซูมเข้าในหน้าเว็บ ใช้ปุ่มใด?", "Ctrl+-", "Ctrl+0", "Ctrl++", "Alt++", "C"),
    ("คืนค่าระดับซูมปกติในหน้าเว็บ ใช้ปุ่มใด?", "Ctrl+0", "Ctrl+1", "Ctrl+9", "Alt+0", "A"),
    ("ย้ายเคอร์เซอร์ไปต้นบรรทัด ใช้ปุ่มใด?", "End", "Home", "Page Down", "Insert", "B"),
    ("ย้ายเคอร์เซอร์ไปท้ายบรรทัด ใช้ปุ่มใด?", "Home", "Page Up", "End", "Delete", "C"),
    ("ลบตัวอักษรทางขวาของเคอร์เซอร์ ใช้ปุ่มใด?", "Backspace", "Delete", "Insert", "Home", "B"),
    ("เลือกข้อความทีละคำทางขวา ใช้ปุ่มใด?", "Ctrl+Shift+Right", "Alt+Right", "Shift+End", "Ctrl+Right", "A"),
    ("เลือกข้อความตั้งแต่เคอร์เซอร์ถึงต้นบรรทัด ใช้ปุ่มใด?", "Ctrl+Home", "Shift+Home", "Alt+Home", "Ctrl+Shift+Up", "B"),
    ("ย้ายไปต้นเอกสารในโปรแกรมแก้ไขข้อความส่วนใหญ่ ใช้ปุ่มใด?", "Ctrl+End", "Alt+End", "Ctrl+Home", "Shift+Home", "C"),
    ("เปิดหน้าต่างค้นหาและแทนที่ในโปรแกรม Office ส่วนใหญ่ ใช้ปุ่มใด?", "Ctrl+H", "Ctrl+G", "Ctrl+R", "Ctrl+K", "A"),
    ("ทำข้อความเป็นตัวหนาในโปรแกรมที่รองรับ ใช้ปุ่มใด?", "Ctrl+I", "Ctrl+B", "Ctrl+U", "Ctrl+M", "B"),
    ("ทำข้อความเป็นตัวเอียงในโปรแกรมที่รองรับ ใช้ปุ่มใด?", "Ctrl+B", "Ctrl+U", "Ctrl+I", "Ctrl+L", "C"),
    ("ขีดเส้นใต้ข้อความในโปรแกรมที่รองรับ ใช้ปุ่มใด?", "Ctrl+U", "Ctrl+I", "Ctrl+E", "Ctrl+J", "A"),
    ("จัดข้อความชิดซ้ายในโปรแกรมประมวลผลคำส่วนใหญ่ ใช้ปุ่มใด?", "Ctrl+R", "Ctrl+E", "Ctrl+L", "Ctrl+J", "C"),
    ("จัดข้อความกึ่งกลางในโปรแกรมประมวลผลคำส่วนใหญ่ ใช้ปุ่มใด?", "Ctrl+L", "Ctrl+E", "Ctrl+R", "Ctrl+J", "B"),
    ("แทรกไฮเปอร์ลิงก์ในโปรแกรม Office ส่วนใหญ่ ใช้ปุ่มใด?", "Ctrl+K", "Ctrl+H", "Ctrl+M", "Ctrl+Shift+K", "A"),
    ("ยกเลิกการเลือกหรือปิดกล่องโต้ตอบบางชนิด ใช้ปุ่มใด?", "Enter", "Tab", "Esc", "Space", "C"),
    ("ยืนยันคำสั่งหรือกดปุ่มที่เลือกในกล่องโต้ตอบ ใช้ปุ่มใด?", "Enter", "Esc", "Shift", "Caps Lock", "A"),
    ("สลับภาษา/รูปแบบแป้นพิมพ์ใน Windows โดยค่าทั่วไป ใช้ปุ่มใด?", "Win+Space", "Ctrl+Space เสมอ", "Alt+F4", "Ctrl+P", "A"),
    ("เปิดเมนู Quick Link ใน Windows ใช้ปุ่มใด?", "Win+X", "Win+C", "Win+Q", "Win+Z", "A"),
    ("เปิดมุมมอง Task View ใน Windows ใช้ปุ่มใด?", "Win+Tab", "Alt+F4", "Ctrl+Tab", "Win+R", "A"),
    ("ย่อหน้าต่างทั้งหมดให้เล็กสุดใน Windows ใช้ปุ่มใด?", "Win+M", "Win+P", "Win+I", "Win+S", "A"),
    ("เปิดแถบค้นหาใน Windows ใช้ปุ่มใด?", "Win+S", "Win+E", "Win+L", "Win+U", "A"),
]

# คลัง Computer Knowledge Test: พื้นฐานคอมพิวเตอร์ ฮาร์ดแวร์ ซอฟต์แวร์ ระบบเครือข่าย และความปลอดภัย
COMPUTER_QUESTIONS = [
    ("อุปกรณ์ใดเป็นหน่วยประมวลผลกลางของคอมพิวเตอร์?", "RAM", "CPU", "SSD", "GPU", "B"),
    ("RAM มีหน้าที่หลักอย่างไร?", "เก็บข้อมูลถาวร", "แสดงผลภาพ", "เก็บข้อมูลชั่วคราวระหว่างทำงาน", "จ่ายไฟให้เครื่อง", "C"),
    ("อุปกรณ์ใดใช้เก็บข้อมูลแบบถาวร?", "RAM", "CPU", "SSD", "พัดลม", "C"),
    ("อุปกรณ์ใดทำหน้าที่แสดงผลภาพ?", "Monitor", "Keyboard", "Mouse", "Microphone", "A"),
    ("อุปกรณ์ใดใช้ป้อนตัวอักษรเข้าสู่คอมพิวเตอร์?", "Printer", "Speaker", "Monitor", "Keyboard", "D"),
    ("เมนบอร์ด (Motherboard) ทำหน้าที่ใด?", "พิมพ์เอกสาร", "เชื่อมต่ออุปกรณ์ต่าง ๆ ในเครื่อง", "เก็บไฟล์สำรอง", "แสดงภาพ", "B"),
    ("GPU เกี่ยวข้องกับงานประเภทใดมากที่สุด?", "ประมวลผลกราฟิก", "จัดเก็บไฟล์", "รับเสียง", "เชื่อมต่ออินเทอร์เน็ต", "A"),
    ("อุปกรณ์ใดจ่ายพลังงานไฟฟ้าให้ส่วนประกอบคอมพิวเตอร์?", "SSD", "RAM", "Power Supply", "Heatsink", "C"),
    ("ข้อใดเป็นระบบปฏิบัติการ?", "Microsoft Word", "Windows 11", "Google Chrome", "Photoshop", "B"),
    ("ซอฟต์แวร์ (Software) หมายถึงอะไร?", "ชิ้นส่วนอิเล็กทรอนิกส์", "สายเชื่อมต่อ", "โปรแกรมหรือชุดคำสั่ง", "อุปกรณ์จัดเก็บข้อมูล", "C"),
    ("ข้อใดเป็นเว็บเบราว์เซอร์?", "Google Chrome", "Windows", "Excel", "BIOS", "A"),
    ("นามสกุลไฟล์ .docx มักเป็นไฟล์ประเภทใด?", "รูปภาพ", "เอกสาร Word", "เสียง", "วิดีโอ", "B"),
    ("นามสกุลไฟล์ .xlsx ใช้กับโปรแกรมใดเป็นหลัก?", "PowerPoint", "Paint", "Excel", "Notepad", "C"),
    ("PDF เหมาะกับการใช้งานแบบใด?", "เก็บระบบปฏิบัติการ", "แสดงเอกสารโดยคงรูปแบบหน้า", "เพิ่มความเร็ว CPU", "เชื่อมต่อ Wi-Fi", "B"),
    ("การสำรองข้อมูล (Backup) มีประโยชน์อย่างไร?", "ทำให้จอใหญ่ขึ้น", "ลดความละเอียดภาพ", "ช่วยกู้คืนข้อมูลเมื่อสูญหาย", "เพิ่มความเร็วอินเทอร์เน็ต", "C"),
    ("อินเทอร์เน็ต (Internet) คืออะไร?", "เครือข่ายคอมพิวเตอร์ทั่วโลกที่เชื่อมโยงกัน", "โปรแกรมพิมพ์งาน", "อุปกรณ์เก็บข้อมูล", "ระบบไฟฟ้า", "A"),
    ("Wi-Fi ใช้สำหรับอะไร?", "ระบายความร้อน", "เชื่อมต่อเครือข่ายแบบไร้สาย", "พิมพ์เอกสาร", "จัดเก็บไฟล์", "B"),
    ("Router มีหน้าที่หลักอย่างไร?", "ประมวลผลภาพ", "สแกนไวรัส", "เชื่อมต่อและกระจายเครือข่าย", "แสดงผล", "C"),
    ("IP Address ใช้เพื่ออะไร?", "ระบุอุปกรณ์บนเครือข่าย", "เพิ่มพื้นที่ RAM", "เข้ารหัสไฟล์ทุกชนิด", "ปรับความสว่างจอ", "A"),
    ("LAN หมายถึงเครือข่ายลักษณะใด?", "เครือข่ายเฉพาะบริเวณ", "เครือข่ายดาวเทียมเท่านั้น", "ระบบปฏิบัติการ", "หน่วยความจำ", "A"),
    ("รหัสผ่านที่ปลอดภัยควรมีลักษณะอย่างไร?", "ใช้ 123456", "ใช้วันเกิด", "ยาวและผสมตัวอักษร ตัวเลข และสัญลักษณ์", "ใช้ชื่อเล่นอย่างเดียว", "C"),
    ("Phishing คืออะไร?", "การเพิ่มความเร็วเครื่อง", "การหลอกลวงเพื่อขโมยข้อมูล", "การสำรองไฟล์", "การบีบอัดข้อมูล", "B"),
    ("โปรแกรม Antivirus มีหน้าที่ใด?", "สร้างงานนำเสนอ", "ตัดต่อวิดีโอ", "ตรวจจับและป้องกันมัลแวร์", "เพิ่มพื้นที่จอ", "C"),
    ("Malware หมายถึงอะไร?", "ซอฟต์แวร์ประสงค์ร้าย", "อุปกรณ์เครือข่าย", "หน่วยความจำหลัก", "ระบบสำรองไฟ", "A"),
    ("เหตุใดจึงควรอัปเดตระบบปฏิบัติการ?", "เพื่อเปลี่ยนสีเครื่องเท่านั้น", "เพื่อแก้ไขข้อผิดพลาดและช่องโหว่", "เพื่อให้ไฟล์หาย", "เพื่อปิดระบบป้องกัน", "B"),
    ("Cloud Storage คืออะไร?", "การเก็บข้อมูลบนบริการออนไลน์", "การเก็บข้อมูลใน RAM", "พัดลมระบายความร้อน", "การ์ดแสดงผล", "A"),
    ("หน่วยข้อมูลใดมีขนาดใหญ่กว่าโดยทั่วไป?", "KB", "MB", "GB", "Byte", "C"),
    ("1 Byte ประกอบด้วยกี่บิต?", "4", "8", "16", "32", "B"),
    ("ระบบเลขฐานสองใช้ตัวเลขใด?", "0 และ 1", "1 ถึง 9", "0 ถึง 7", "0 ถึง 9", "A"),
    ("USB ใช้สำหรับอะไร?", "เชื่อมต่ออุปกรณ์และถ่ายโอนข้อมูล", "ประมวลผลคำสั่งแทน CPU", "แสดงผลภาพเท่านั้น", "ระบายความร้อน", "A"),
    ("อุปกรณ์ใดใช้สั่งงานตัวชี้บนหน้าจอ?", "Printer", "Mouse", "Speaker", "Scanner", "B"),
    ("UPS มีประโยชน์อย่างไร?", "เพิ่มความเร็ว Wi-Fi", "สำรองไฟชั่วคราวเมื่อไฟดับ", "เพิ่มความจุ SSD", "ขยายภาพ", "B"),
    ("Open Source Software หมายถึงอะไร?", "ซอฟต์แวร์ที่ไม่มีหน้าจอ", "ซอฟต์แวร์ที่เปิดเผยซอร์สโค้ดตามเงื่อนไขสัญญาอนุญาต", "ซอฟต์แวร์ที่ใช้ได้เฉพาะออฟไลน์", "ซอฟต์แวร์ที่เป็นไวรัส", "B"),
    ("GUI ย่อมาจากอะไร?", "General User Internet", "Graphical User Interface", "Global Utility Input", "Graphic Unit Integration", "B"),
    ("BIOS/UEFI เกี่ยวข้องกับงานใด?", "เริ่มต้นและตั้งค่าฮาร์ดแวร์ก่อนโหลดระบบปฏิบัติการ", "เล่นเพลง", "พิมพ์เอกสาร", "ส่งอีเมล", "A"),
]

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL UNIQUE,
            opt_a TEXT NOT NULL, opt_b TEXT NOT NULL,
            opt_c TEXT NOT NULL, opt_d TEXT NOT NULL,
            answer TEXT NOT NULL
        )""")
        columns = [row["name"] for row in conn.execute("PRAGMA table_info(questions)").fetchall()]
        if "category" not in columns:
            conn.execute("ALTER TABLE questions ADD COLUMN category TEXT NOT NULL DEFAULT 'keyboard'")
        conn.execute("""CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            score INTEGER NOT NULL, total INTEGER NOT NULL,
            time_used INTEGER NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        # ข้อมูลเดิมทั้งหมดเป็นหมวด Keyboard และคงคะแนนเก่าไว้
        conn.execute("UPDATE questions SET category='keyboard' WHERE category IS NULL OR category=''")
        for item in SAMPLE_QUESTIONS:
            conn.execute("""INSERT OR IGNORE INTO questions
                (question,opt_a,opt_b,opt_c,opt_d,answer,category) VALUES (?,?,?,?,?,?,?)""", (*item, "keyboard"))
        for item in COMPUTER_QUESTIONS:
            conn.execute("""INSERT OR IGNORE INTO questions
                (question,opt_a,opt_b,opt_c,opt_d,answer,category) VALUES (?,?,?,?,?,?,?)""", (*item, "computer"))
        for category, bank in (
            ("network", NETWORK_QUESTIONS),
            ("cyber", CYBER_QUESTIONS),
            ("hardware", HARDWARE_QUESTIONS),
        ):
            for item in bank:
                conn.execute("""INSERT OR IGNORE INTO questions
                    (question,opt_a,opt_b,opt_c,opt_d,answer,category) VALUES (?,?,?,?,?,?,?)""", (*item, category))

@app.route("/")
def index():
    with get_db() as conn:
        counts = {
            "keyboard": conn.execute("SELECT COUNT(*) FROM questions WHERE category='keyboard'").fetchone()[0],
            "computer": conn.execute("SELECT COUNT(*) FROM questions WHERE category='computer'").fetchone()[0],
            "network": conn.execute("SELECT COUNT(*) FROM questions WHERE category='network'").fetchone()[0],
            "cyber": conn.execute("SELECT COUNT(*) FROM questions WHERE category='cyber'").fetchone()[0],
            "hardware": conn.execute("SELECT COUNT(*) FROM questions WHERE category='hardware'").fetchone()[0]
        }
    return render_template("index.html", counts=counts, questions_per_round=QUESTIONS_PER_ROUND)

@app.route("/quiz")
def quiz():
    category = request.args.get("category", "keyboard")
    if category not in ("keyboard", "computer", "network", "cyber", "hardware"):
        return redirect(url_for("index"))
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM questions WHERE category=?", (category,)).fetchall()
    if len(rows) < QUESTIONS_PER_ROUND:
        return redirect(url_for("index"))
    chosen = random.sample(rows, QUESTIONS_PER_ROUND)
    session["quiz_ids"] = [q["id"] for q in chosen]
    session["quiz_category"] = category
    return render_template("quiz.html", questions=chosen)

@app.route("/submit", methods=["POST"])
def submit():
    quiz_ids = session.pop("quiz_ids", [])
    session.pop("quiz_category", None)
    if not quiz_ids:
        return redirect(url_for("index"))
    placeholders = ",".join("?" for _ in quiz_ids)
    with get_db() as conn:
        questions = conn.execute(f"SELECT * FROM questions WHERE id IN ({placeholders})", quiz_ids).fetchall()
        by_id = {q["id"]: q for q in questions}
        score, results = 0, []
        for qid in quiz_ids:
            q = by_id.get(qid)
            if q is None: continue
            selected = request.form.get(f"q_{q['id']}", "")
            correct = selected == q["answer"]
            score += int(correct)
            options = {"A": q["opt_a"], "B": q["opt_b"], "C": q["opt_c"], "D": q["opt_d"]}
            results.append({"question":q["question"], "user_answer":options.get(selected,"ไม่ได้ตอบ"),
                "correct_answer":options[q["answer"]], "is_correct":correct})
        try: time_used = max(0, min(int(request.form.get("time_used","0")),86400))
        except ValueError: time_used = 0
        conn.execute("INSERT INTO scores (score,total,time_used) VALUES (?,?,?)",(score,len(results),time_used))
    return render_template("result.html",score=score,total=len(results),time_used=time_used,results=results)

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1",port=5000,debug=False)

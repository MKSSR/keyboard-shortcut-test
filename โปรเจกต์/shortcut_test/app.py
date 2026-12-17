from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import random
from pathlib import Path

app = Flask(__name__)
app.secret_key = "keyboard-shortcut-test-local-session-key"
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "quiz.db"
QUESTIONS_PER_ROUND = 10

# คลังคำถามคำสั่งลัดทั่วไปบน Windows และโปรแกรมที่ใช้กันแพร่หลาย
# หมายเหตุ: บางคำสั่งอาจแตกต่างตามโปรแกรมหรือเวอร์ชัน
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
        conn.execute("""CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            time_used INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        # เติมคลังคำถามใหม่โดยไม่ลบหรือทำซ้ำข้อมูลเดิม
        for item in SAMPLE_QUESTIONS:
            conn.execute("""INSERT OR IGNORE INTO questions
                (question,opt_a,opt_b,opt_c,opt_d,answer) VALUES (?,?,?,?,?,?)""", item)

@app.route("/")
def index():
    with get_db() as conn:
        question_count = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    return render_template("index.html", question_count=question_count,
                           questions_per_round=QUESTIONS_PER_ROUND)

@app.route("/quiz")
def quiz():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM questions").fetchall()
    if len(rows) < QUESTIONS_PER_ROUND:
        return redirect(url_for("index"))
    chosen = random.sample(rows, QUESTIONS_PER_ROUND)
    session["quiz_ids"] = [q["id"] for q in chosen]
    questions = chosen
    return render_template("quiz.html", questions=questions)

@app.route("/submit", methods=["POST"])
def submit():
    quiz_ids = session.pop("quiz_ids", [])
    if not quiz_ids:
        return redirect(url_for("index"))
    placeholders = ",".join("?" for _ in quiz_ids)
    with get_db() as conn:
        questions = conn.execute(
            f"SELECT * FROM questions WHERE id IN ({placeholders})", quiz_ids
        ).fetchall()
        by_id = {q["id"]: q for q in questions}
        score = 0
        results = []
        for qid in quiz_ids:
            q = by_id.get(qid)
            if q is None:
                continue
            selected = request.form.get(f"q_{q['id']}", "")
            correct = selected == q["answer"]
            score += int(correct)
            options = {"A": q["opt_a"], "B": q["opt_b"], "C": q["opt_c"], "D": q["opt_d"]}
            results.append({
                "question": q["question"],
                "user_answer": options.get(selected, "ไม่ได้ตอบ"),
                "correct_answer": options[q["answer"]],
                "is_correct": correct
            })
        try:
            time_used = max(0, min(int(request.form.get("time_used", "0")), 86400))
        except ValueError:
            time_used = 0
        conn.execute("INSERT INTO scores (score,total,time_used) VALUES (?,?,?)",
                     (score, len(results), time_used))
    return render_template("result.html", score=score, total=len(results),
                           time_used=time_used, results=results)

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)

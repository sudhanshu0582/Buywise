from flask import (Flask, render_template, request, redirect,
                   jsonify, g, url_for, session, flash, make_response)
import sqlite3
from datetime import datetime
import os, hashlib, secrets, csv, io, random
from functools import wraps

BASE_DIR = os.path.dirname(__file__)
DB_PATH  = os.path.join(BASE_DIR, 'decisions.db')

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = secrets.token_hex(24)

# ── DB helpers ────────────────────────────────────────────────────────────────
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        username      TEXT    UNIQUE NOT NULL,
        email         TEXT    UNIQUE NOT NULL,
        password_hash TEXT    NOT NULL,
        avatar_color  TEXT    DEFAULT '#00d4ff',
        created_at    TEXT    DEFAULT CURRENT_TIMESTAMP
    );""")
    cur.execute("""CREATE TABLE IF NOT EXISTS decisions (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id    INTEGER,
        item_name  TEXT    NOT NULL,
        category   TEXT    DEFAULT 'Other',
        price      REAL    DEFAULT 0,
        q1  INTEGER DEFAULT 0,
        q2  INTEGER DEFAULT 0,
        q3  INTEGER DEFAULT 0,
        q4  INTEGER DEFAULT 0,
        q5  INTEGER DEFAULT 0,
        q6  INTEGER DEFAULT 0,
        q7  INTEGER DEFAULT 0,
        q8  INTEGER DEFAULT 0,
        score      INTEGER DEFAULT 0,
        result     TEXT,
        notes      TEXT    DEFAULT '',
        regretted  INTEGER DEFAULT 0,
        created_at TEXT    DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );""")
    conn.commit()
    conn.close()

# ── Auth helpers ──────────────────────────────────────────────────────────────
def hash_pw(p):
    return hashlib.sha256(p.encode()).hexdigest()

def login_required(f):
    @wraps(f)
    def dec(*a, **kw):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*a, **kw)
    return dec

AVATAR_COLORS = ['#00d4ff','#7b2fff','#ff6b6b','#ffd93d','#00e676',
                 '#ff9f43','#ee5a24','#0abde3','#10ac84','#5f27cd']

QUESTIONS = [
    "Do you truly need this right now?",
    "Will you use it regularly (weekly or more)?",
    "Is it within your budget without going into debt?",
    "Have you researched the best available options?",
    "Does it add real, lasting value to your life?",
    "Have you waited at least 48 hours before deciding?",
    "Is there a good return or warranty policy?",
    "Would your future self thank you for this purchase?",
]

CATEGORIES = ['Electronics','Clothing & Fashion','Food & Grocery',
              'Entertainment','Travel','Health & Fitness',
              'Books & Education','Home & Furniture','Other']

INSIGHTS = {
    'BUY': [
        "Great choice! This purchase aligns well with your needs.",
        "All signs point to a smart buy. Go for it!",
        "Your thoughtful analysis shows this is a solid investment.",
    ],
    'THINK AGAIN': [
        "Mixed signals — sleep on it before swiping that card.",
        "Not quite justified yet. A few more days won't hurt.",
        "Almost there, but some doubts remain. Revisit in a week.",
    ],
    "DON'T BUY": [
        "Your wallet is safe today! Skip this one.",
        "Future you will thank present you for holding back.",
        "The numbers don't lie — pass on this for now.",
    ],
}

def get_insight(result):
    return random.choice(INSIGHTS.get(result, ["Decision recorded."]))

# ── Auth routes ───────────────────────────────────────────────────────────────
@app.route('/register', methods=['GET','POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username','').strip()
        email    = request.form.get('email','').strip()
        password = request.form.get('password','')
        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('register.html')
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return render_template('register.html')
        db    = get_db()
        color = random.choice(AVATAR_COLORS)
        try:
            db.execute("INSERT INTO users (username,email,password_hash,avatar_color) VALUES (?,?,?,?)",
                       (username, email, hash_pw(password), color))
            db.commit()
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already taken.', 'error')
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username','').strip()
        password = request.form.get('password','')
        user = get_db().execute(
            "SELECT * FROM users WHERE username=? AND password_hash=?",
            (username, hash_pw(password))).fetchone()
        if user:
            session['user_id']      = user['id']
            session['username']     = user['username']
            session['avatar_color'] = user['avatar_color']
            return redirect(url_for('dashboard'))
        flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ── Core routes ───────────────────────────────────────────────────────────────
@app.route('/')
@login_required
def index():
    return render_template('index.html', questions=QUESTIONS, categories=CATEGORIES)

@app.route('/process', methods=['POST'])
@login_required
def process():
    item_name = request.form.get('item_name','').strip() or 'Unnamed Item'
    category  = request.form.get('category','Other')
    notes     = request.form.get('notes','').strip()
    try:
        price = float(request.form.get('price','0'))
    except:
        price = 0.0

    q = []
    for i in range(1, 9):
        try:
            q.append(int(request.form.get(f"q{i}", "0")))
        except:
            q.append(0)

    raw   = sum(q)
    score = int(round((raw / 8) * 10)) if raw > 0 else 0
    if raw > 0 and score < 1:
        score = 1

    result = 'BUY' if score >= 7 else ("THINK AGAIN" if score >= 4 else "DON'T BUY")

    db  = get_db()
    cur = db.execute("""INSERT INTO decisions
        (user_id,item_name,category,price,q1,q2,q3,q4,q5,q6,q7,q8,score,result,notes,created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (session['user_id'], item_name, category, price,
         q[0],q[1],q[2],q[3],q[4],q[5],q[6],q[7],
         score, result, notes, datetime.now().isoformat()))
    db.commit()
    return redirect(url_for('result', did=cur.lastrowid))

@app.route('/result/<int:did>')
@login_required
def result(did):
    d = get_db().execute(
        "SELECT * FROM decisions WHERE id=? AND user_id=?",
        (did, session['user_id'])).fetchone()
    if not d:
        return redirect(url_for('index'))
    insight  = get_insight(d['result'])
    answered = sum([d['q1'],d['q2'],d['q3'],d['q4'],d['q5'],d['q6'],d['q7'],d['q8']])
    qs       = dict(zip(QUESTIONS, [d[f'q{i}'] for i in range(1,9)]))
    return render_template('result.html', d=d, insight=insight, answered=answered, qs=qs)

@app.route('/dashboard')
@login_required
def dashboard():
    db  = get_db()
    uid = session['user_id']
    user      = db.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    total     = db.execute("SELECT COUNT(*) as c FROM decisions WHERE user_id=?", (uid,)).fetchone()['c']
    buys      = db.execute("SELECT COUNT(*) as c FROM decisions WHERE user_id=? AND result='BUY'", (uid,)).fetchone()['c']
    think     = db.execute("SELECT COUNT(*) as c FROM decisions WHERE user_id=? AND result='THINK AGAIN'", (uid,)).fetchone()['c']
    dont      = db.execute("SELECT COUNT(*) as c FROM decisions WHERE user_id=? AND result=\"DON'T BUY\"", (uid,)).fetchone()['c']
    saved_row = db.execute("SELECT SUM(price) as s FROM decisions WHERE user_id=? AND result=\"DON'T BUY\"", (uid,)).fetchone()
    money_saved = saved_row['s'] or 0
    spent_row = db.execute("SELECT SUM(price) as s FROM decisions WHERE user_id=? AND result='BUY'", (uid,)).fetchone()
    money_spent = spent_row['s'] or 0
    avg_row   = db.execute("SELECT AVG(score) as a FROM decisions WHERE user_id=?", (uid,)).fetchone()
    avg_score = round(avg_row['a'] or 0, 1)
    recent    = db.execute("SELECT * FROM decisions WHERE user_id=? ORDER BY created_at DESC LIMIT 5", (uid,)).fetchall()
    cats      = db.execute("SELECT category, COUNT(*) as c FROM decisions WHERE user_id=? GROUP BY category ORDER BY c DESC", (uid,)).fetchall()
    monthly   = db.execute("""
        SELECT strftime('%b %Y', created_at) as month,
               strftime('%Y-%m', created_at) as sort_key,
               COUNT(*) as c
        FROM decisions WHERE user_id=?
        GROUP BY sort_key ORDER BY sort_key DESC LIMIT 6""", (uid,)).fetchall()
    regretted = db.execute("SELECT COUNT(*) as c FROM decisions WHERE user_id=? AND regretted=1", (uid,)).fetchone()['c']
    return render_template('dashboard.html',
        total=total, buys=buys, think=think, dont=dont,
        money_saved=money_saved, money_spent=money_spent,
        avg_score=avg_score, recent=recent, cats=cats,
        monthly=list(reversed(monthly)), regretted=regretted, user=user)

@app.route('/history')
@login_required
def history():
    db     = get_db()
    uid    = session['user_id']
    search = request.args.get('search','').strip()
    cat    = request.args.get('category','')
    res    = request.args.get('result','')

    q, p = "SELECT * FROM decisions WHERE user_id=?", [uid]
    if search:
        q += " AND item_name LIKE ?"; p.append(f'%{search}%')
    if cat:
        q += " AND category=?"; p.append(cat)
    if res:
        q += " AND result=?"; p.append(res)
    q += " ORDER BY created_at DESC LIMIT 500"

    rows = db.execute(q, p).fetchall()
    return render_template('history.html', rows=rows,
        search=search, cat=cat, res=res, categories=CATEGORIES)

@app.route('/delete/<int:did>', methods=['POST'])
@login_required
def delete_decision(did):
    db = get_db()
    db.execute("DELETE FROM decisions WHERE id=? AND user_id=?", (did, session['user_id']))
    db.commit()
    return redirect(url_for('history'))

@app.route('/regret/<int:did>', methods=['POST'])
@login_required
def toggle_regret(did):
    db = get_db()
    d  = db.execute("SELECT regretted FROM decisions WHERE id=? AND user_id=?",
                    (did, session['user_id'])).fetchone()
    if d:
        db.execute("UPDATE decisions SET regretted=? WHERE id=? AND user_id=?",
                   (0 if d['regretted'] else 1, did, session['user_id']))
        db.commit()
    return redirect(url_for('history'))

@app.route('/export/csv')
@login_required
def export_csv():
    db   = get_db()
    rows = db.execute(
        "SELECT item_name,category,price,score,result,notes,regretted,created_at "
        "FROM decisions WHERE user_id=? ORDER BY created_at DESC",
        (session['user_id'],)).fetchall()
    out = io.StringIO()
    w   = csv.writer(out)
    w.writerow(['Item','Category','Price (₹)','Score','Result','Notes','Regretted','Date'])
    for r in rows:
        w.writerow([r['item_name'], r['category'], r['price'], r['score'],
                    r['result'], r['notes'],
                    'Yes' if r['regretted'] else 'No', r['created_at']])
    resp = make_response(out.getvalue())
    resp.headers['Content-Type']        = 'text/csv'
    resp.headers['Content-Disposition'] = 'attachment; filename=buywise_decisions.csv'
    return resp

# ── API ───────────────────────────────────────────────────────────────────────
@app.route('/api/chart-data')
@login_required
def api_chart_data():
    db  = get_db()
    uid = session['user_id']
    summary = db.execute(
        "SELECT result, COUNT(*) as c FROM decisions WHERE user_id=? GROUP BY result", (uid,)
    ).fetchall()
    out = {'buy':0,'think_again':0,'dont_buy':0}
    for r in summary:
        k = (r['result'] or '').upper()
        if k == 'BUY':         out['buy']        = r['c']
        elif k == 'THINK AGAIN': out['think_again'] = r['c']
        else:                   out['dont_buy']   = r['c']
    return jsonify(out)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

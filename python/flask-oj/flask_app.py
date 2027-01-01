from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import judgecpp
import datetime
import os
import json
import random

app = Flask(__name__)
app.secret_key = "my-oj-secret-key"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///oj.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 测试点存放目录
app.config['TESTCASE_FOLDER'] = 'testcases'
os.makedirs(app.config['TESTCASE_FOLDER'], exist_ok=True)
db = SQLAlchemy(app)

# 判题结果里视作 AC 的取值：新版本存 'AC'，旧版本存的是 'AC 通过'
AC_RESULTS = (judgecpp.AC, 'AC 通过')

# ====================== 运势配置（完全按你的需求） ======================
LUCK_LEVELS = [
    {"name": "大吉", "color": "#FF4500", "desc": "诸事皆宜"},
    {"name": "吉", "color": "#FF8C00", "desc": ""},
    {"name": "小吉", "color": "#FFD700", "desc": ""},
    {"name": "中平", "color": "#808080", "desc": ""},
    {"name": "小凶", "color": "#4682B4", "desc": ""},
    {"name": "凶", "color": "#708090", "desc": ""},
    {"name": "大凶", "color": "#2F4F4F", "desc": "诸事不宜"},
]

GOOD_ITEMS = [
    {"key": "sing", "name": "唱歌", "desc": "成为歌神"},
    {"key": "canteen", "name": "去食堂", "desc": "给了双倍的量"},
    {"key": "help_grandma", "name": "扶老奶奶过马路", "desc": "被夸好孩子"},
    {"key": "class", "name": "上课", "desc": "全都会"},
    {"key": "compete", "name": "打比赛", "desc": "AK惊艳全场"},
    {"key": "mc", "name": "玩MC", "desc": "挖到远古残骸"},
    {"key": "worship_boss", "name": "膜拜大佬", "desc": "大佬友好地接受了"},
    {"key": "debug", "name": "调代码", "desc": "不用调，因为本来是对的"},
    {"key": "create_problem", "name": "出题", "desc": "大家称赞好题"},
]

BAD_ITEMS = [
    {"key": "sing", "name": "唱歌", "desc": "被嘲讽唱的难听"},
    {"key": "canteen", "name": "去食堂", "desc": "食堂阿姨手抖"},
    {"key": "help_grandma", "name": "扶老奶奶过马路", "desc": "会被讹"},
    {"key": "class", "name": "上课", "desc": "反正听不懂"},
    {"key": "compete", "name": "打比赛", "desc": "罕见的爆零了"},
    {"key": "mc", "name": "玩MC", "desc": "一不小心被僵尸爆装备"},
    {"key": "worship_boss", "name": "膜拜大佬", "desc": "被大佬鄙视"},
    {"key": "debug", "name": "调代码", "desc": "bug找不到"},
    {"key": "create_problem", "name": "出题", "desc": "无人会做，只因数据炸锅"},
]

# ====================== 数据库模型（新增打卡表，兼容旧版） ======================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Problem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    content = db.Column(db.Text)  # 支持Markdown，前端渲染
    creator_id = db.Column(db.Integer)
    # 存储所有测试点路径 JSON
    testcases = db.Column(db.Text, default='[]')

class Submission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    problem_id = db.Column(db.Integer)
    code = db.Column(db.Text)
    result = db.Column(db.String(50))
    create_time = db.Column(db.DateTime, default=datetime.datetime.now)

# 新增打卡表，兼容旧版数据库（首次运行自动创建）
class CheckIn(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, unique=True, nullable=False)
    last_checkin_date = db.Column(db.String(20), default="")  # 格式: YYYY-MM-DD
    continuous_days = db.Column(db.Integer, default=0)
    today_luck = db.Column(db.String(20), default="")  # 今日运势等级

# ====================== 数据库自动升级（兼容旧版） ======================
# ====================== 数据库自动升级（兼容旧版） ======================
def upgrade_database():
    """自动升级旧版数据库，新增打卡表，不影响原有数据"""
    with app.app_context():
        try:
            inspector = db.inspect(db.engine)
            if 'check_in' not in inspector.get_table_names():
                CheckIn.__table__.create(db.engine)

            # 只有 User 表存在时，才给用户添加打卡记录
            if 'user' in inspector.get_table_names():
                users = User.query.all()
                for u in users:
                    if not CheckIn.query.filter_by(user_id=u.id).first():
                        ci = CheckIn(user_id=u.id)
                        db.session.add(ci)
                db.session.commit()
        except:
            # 首次运行，表还没创建，直接跳过，不报错
            pass

# ====================== 工具函数 ======================
def login_required():
    return 'user_id' in session

def is_admin():
    if not login_required():
        return False
    u = User.query.get(session['user_id'])
    return u and u.is_admin

def get_today_date_str():
    """获取今日日期字符串 YYYY-MM-DD"""
    return datetime.date.today().strftime("%Y-%m-%d")

def get_random_luck():
    """随机生成今日运势"""
    return random.choice([l["name"] for l in LUCK_LEVELS])

def get_luck_config(luck_name):
    """根据运势名称获取配置"""
    return next((l for l in LUCK_LEVELS if l["name"] == luck_name), LUCK_LEVELS[3])

def get_random_good_items(count=2):
    """随机获取指定数量的宜项"""
    return random.sample(GOOD_ITEMS, min(count, len(GOOD_ITEMS)))

def get_random_bad_items(count=2):
    """随机获取指定数量的忌项"""
    return random.sample(BAD_ITEMS, min(count, len(BAD_ITEMS)))

#  favicon 路由（PNG格式，全局自动生效）
from flask import send_from_directory
import os

@app.route('/favicon.png')
@app.route('/favicon.ico')
def favicon():
    return send_from_directory(
        os.path.join(app.root_path, 'static'),
        'favicon.png',  # 你的图标文件名
        mimetype='image/png'
    )

# ====================== 首页（新增打卡&运势入口） ======================
@app.route('/')
def home():
    if login_required():
        return redirect('/problems')  # 首页跳转到打卡运势页
    return redirect('/login')

@app.route('/checkin', methods=['GET', 'POST'])
def checkin():
    if not login_required():
        return redirect('/login')

    # 统一获取用户名
    username = session.get('username', '用户')

    uid = session['user_id']
    ci = CheckIn.query.filter_by(user_id=uid).first()
    today = get_today_date_str()
    today_date = datetime.date.today()
    yesterday = today_date - datetime.timedelta(days=1)

    # 处理打卡提交
    if request.method == 'POST':
        if ci.last_checkin_date == today:
            flash("今天已经打过卡啦！")
            return redirect('/checkin')

        # 生成今日运势
        ci.today_luck = random.choice([l["name"] for l in LUCK_LEVELS])
        ci.last_checkin_date = today

        # 连续天数计算
        if ci.last_checkin_date == yesterday.strftime("%Y-%m-%d"):
            ci.continuous_days += 1
        else:
            ci.continuous_days = 1

        db.session.commit()
        flash("打卡成功！今日运势已生成！")
        return redirect('/checkin')

    # 今天是否已打卡
    has_checked = (ci.last_checkin_date == today)

    # 未打卡：传递用户名
    if not has_checked:
        return render_template('checkin.html',
                               username=username,
                               checked=has_checked)

    # 已打卡：加载运势
    luck = next((x for x in LUCK_LEVELS if x["name"] == ci.today_luck), LUCK_LEVELS[3])
    luck_desc = luck["desc"]
    good = []
    bad = []

    if luck["name"] == "大吉":
        luck_desc = "诸事皆宜"
    elif luck["name"] == "大凶":
        luck_desc = "诸事不宜"
    else:
        import hashlib
        seed = hashlib.md5((str(uid) + today).encode()).digest()
        rnd = random.Random(seed)
        good = rnd.sample(GOOD_ITEMS, 2)
        bad = rnd.sample(BAD_ITEMS, 2)

    return render_template('checkin.html',
                           username=username,  # 统一传用户名
                           luck=luck,
                           luck_desc=luck_desc,
                           good=good,
                           bad=bad,
                           checked=has_checked,
                           continuous_days=ci.continuous_days)

# ====================== 登录 ======================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            return redirect('/checkin')
        return "账号或密码错误"
    return render_template('login.html')

# ====================== 注册 ======================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            return "用户名已存在"
        new_user = User(
            username=username,
            password=generate_password_hash(password),
            is_admin=False
        )
        db.session.add(new_user)
        db.session.flush()

        # 只创建空打卡记录，不会自动打卡
        ci = CheckIn(
            user_id=new_user.id,
            last_checkin_date="",    # 未打卡
            continuous_days=0,
            today_luck=""
        )
        db.session.add(ci)
        db.session.commit()

        return "注册成功！<a href='/login'>登录</a>"
    return render_template('register.html')

# ====================== 退出 ======================
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# ====================== 题库（支持Markdown渲染） ======================
@app.route('/problems')
def problem_list():
    if not login_required():
        return redirect('/login')
    problems = Problem.query.all()
    return render_template('problems.html', problems=problems)

# ====================== 题目详情页（新增，支持Markdown渲染） ======================
@app.route('/problem/<int:pid>')
def problem_detail(pid):
    if not login_required():
        return redirect('/login')
    p = Problem.query.get_or_404(pid)
    return render_template('problem_detail.html', p=p)

# ====================== 创建题目（任意数量测试点，支持Markdown） ======================
@app.route('/create', methods=['GET', 'POST'])
def create():
    if not login_required():
        return redirect('/login')

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']  # 直接存储Markdown文本

        # 创建题目专属测试点目录
        problem_dir = os.path.join(app.config['TESTCASE_FOLDER'], f'p_{int(datetime.datetime.now().timestamp())}')
        os.makedirs(problem_dir, exist_ok=True)

        testcases = []
        # 获取所有测试点
        input_files = request.files.getlist('test_input[]')
        output_files = request.files.getlist('test_output[]')

        for idx, (in_file, out_file) in enumerate(zip(input_files, output_files)):
            if in_file and out_file:
                in_path = os.path.join(problem_dir, f'{idx}.in')
                out_path = os.path.join(problem_dir, f'{idx}.out')
                in_file.save(in_path)
                out_file.save(out_path)
                testcases.append({'in': in_path, 'out': out_path})

        p = Problem(
            title=title,
            content=content,
            creator_id=session['user_id'],
            testcases=json.dumps(testcases)
        )
        db.session.add(p)
        db.session.commit()
        return redirect('/problems')

    return render_template('create_problem.html')

# ====================== 提交判题（多测试点全部通过才算 AC） ======================
@app.route('/submit/<int:pid>', methods=['GET', 'POST'])
def submit(pid):
    if not login_required():
        return redirect('/login')
    p = Problem.query.get_or_404(pid)

    if request.method == 'POST':
        code = request.form['code']
        testcases = json.loads(p.testcases)
        final = judgecpp.AC
        message = ''

        for case in testcases:
            try:
                with open(case['in'], 'r', encoding='utf-8') as f:
                    indata = f.read()
                with open(case['out'], 'r', encoding='utf-8') as f:
                    outdata = f.read()

                verdict, detail = judgecpp.judge(indata, outdata, code)
                if verdict != judgecpp.AC:
                    final = verdict
                    message = detail
                    break
            except Exception as e:
                final = judgecpp.RE
                message = f'测试点异常: {str(e)}'
                break

        sub = Submission(
            user_id=session['user_id'],
            problem_id=pid,
            code=code,
            result=final
        )
        db.session.add(sub)
        db.session.commit()
        return f"判题结果：{message or judgecpp.AC_MESSAGE}<br><a href='/my_submissions'>查看我的提交</a>"

    return render_template('submit.html', p=p)

# ====================== 我的提交 ======================
@app.route('/my_submissions')
def my_submissions():
    if not login_required():
        return redirect('/login')
    subs = Submission.query.filter_by(user_id=session['user_id']).order_by(Submission.create_time.desc()).all()
    return render_template('my_submissions.html', subs=subs)

# ====================== 排名（修复AC统计错误） ======================
@app.route('/rank')
def rank():
    from sqlalchemy import func, case

    # 子查询：每个用户 + 题目，是否 AC（1=AC，0=不是）
    # 修复：确保每个题目只统计一次AC，避免重复计数
    ac_sub = db.session.query(
        Submission.user_id,
        Submission.problem_id,
        func.max(case((Submission.result.in_(AC_RESULTS), 1), else_=0)).label('ac')
    ).group_by(Submission.user_id, Submission.problem_id).subquery()

    # 每个用户总AC数（正确统计不重复的题目AC）
    ac_sum = db.session.query(
        ac_sub.c.user_id,
        func.sum(ac_sub.c.ac).label('ac_count')
    ).group_by(ac_sub.c.user_id).subquery()

    # 每个用户总提交数（正确统计所有提交）
    sub_count = db.session.query(
        Submission.user_id,
        func.count(Submission.id).label('total_sub')
    ).group_by(Submission.user_id).subquery()

    # 最终排名：按AC数降序，提交数升序
    data = db.session.query(
        User.username,
        func.coalesce(ac_sum.c.ac_count, 0).label('ac_count'),
        func.coalesce(sub_count.c.total_sub, 0).label('total_sub')
    ).outerjoin(ac_sum, User.id == ac_sum.c.user_id)\
     .outerjoin(sub_count, User.id == sub_count.c.user_id)\
     .order_by(func.coalesce(ac_sum.c.ac_count, 0).desc(), func.coalesce(sub_count.c.total_sub, 0))\
     .all()

    return render_template('rank.html', rank=data)

# ====================== 管理员 ======================
@app.route('/admin')
def admin():
    if not is_admin():
        return "无权限"
    return render_template('admin.html',
                           users=User.query.all(),
                           problems=Problem.query.all(),
                           subs=Submission.query.all())

@app.route('/admin/del_user/<int:uid>')
def admin_del_user(uid):
    if not is_admin(): return "no"
    u = User.query.get(uid)
    if u and not u.is_admin:
        # 同步删除用户打卡记录
        ci = CheckIn.query.filter_by(user_id=uid).first()
        if ci:
            db.session.delete(ci)
        db.session.delete(u)
        db.session.commit()
    return redirect('/admin')

@app.route('/admin/reset_pwd/<int:uid>')
def admin_reset_pwd(uid):
    if not is_admin(): return "no"
    u = User.query.get(uid)
    if u:
        u.password = generate_password_hash("123456")
        db.session.commit()
    return redirect('/admin')

@app.route('/admin/del_problem/<int:pid>')
def admin_del_problem(pid):
    if not is_admin(): return "no"
    p = Problem.query.get(pid)
    if p:
        db.session.delete(p)
        db.session.commit()
    return redirect('/admin')

# ====================== 创建管理员 ======================
@app.route('/admin/create_master')
def create_master():
    try:
        # 先查有没有管理员
        if User.query.filter_by(is_admin=True).first():
            return "管理员已存在"

        # 创建管理员
        admin = User(
            username="admin",
            password=generate_password_hash("OJ-default123456"),
            is_admin=True
        )
        db.session.add(admin)
        # 必须 flush 拿到 admin.id，再建打卡记录
        db.session.flush()

        # 为管理员创建打卡记录
        ci = CheckIn(user_id=admin.id)
        db.session.add(ci)

        db.session.commit()
        return "管理员创建成功！账号：admin 密码：OJ-default123456"

    except Exception as e:
        db.session.rollback()  # 关键：出错回滚，避免锁库
        return f"创建失败：{str(e)}"

# ====================== 初始化（自动升级数据库） ======================
with app.app_context():
    db.create_all()
    upgrade_database()  # 自动升级旧版数据库
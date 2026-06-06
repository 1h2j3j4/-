from flask import Flask, render_template_string, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = '123456'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///grades.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# 数据库模型
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.String(10), default='男')
    class_name = db.Column(db.String(50))
    math = db.Column(db.Float, default=0)
    chinese = db.Column(db.Float, default=0)
    english = db.Column(db.Float, default=0)
    python = db.Column(db.Float, default=0)

# 创建表
with app.app_context():
    db.create_all()

# 主模板
MAIN_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>成绩管理系统</title>
    <style>
        *{margin:0;padding:0;box-sizing:border-box}
        body{font-family:Microsoft YaHei;background:#f0f2f5}
        .nav{background:#4CAF50;padding:15px;text-align:center}
        .nav a{color:white;text-decoration:none;margin:0 15px;font-size:16px}
        .container{max-width:1200px;margin:20px auto;background:white;padding:20px;border-radius:8px;box-shadow:0 2px 5px rgba(0,0,0,0.1)}
        table{width:100%;border-collapse:collapse}
        th,td{padding:12px;text-align:center;border-bottom:1px solid #ddd}
        th{background:#4CAF50;color:white}
        .btn-edit{background:#2196F3;color:white;padding:5px 10px;text-decoration:none;border-radius:3px;margin:0 2px}
        .btn-del{background:#f44336;color:white;padding:5px 10px;text-decoration:none;border-radius:3px;margin:0 2px}
        .btn-add{background:#4CAF50;color:white;padding:10px 20px;text-decoration:none;border-radius:4px;display:inline-block;margin-bottom:20px}
        .stats{display:flex;gap:15px;margin-bottom:20px;flex-wrap:wrap}
        .stat-card{background:#e3f2fd;padding:15px;border-radius:8px;flex:1;min-width:120px;text-align:center}
        .stat-value{font-size:28px;font-weight:bold;color:#1976D2}
        .form-group{margin-bottom:15px}
        .form-group label{display:block;margin-bottom:5px;font-weight:bold}
        .form-group input,.form-group select{width:100%;padding:10px;border:1px solid #ddd;border-radius:4px}
        button{background:#4CAF50;color:white;padding:10px 30px;border:none;border-radius:4px;cursor:pointer;font-size:16px}
        .search-box{display:flex;gap:10px;margin-bottom:20px}
        .search-box input{flex:1;padding:10px;border:1px solid #ddd;border-radius:4px}
        .alert{padding:10px;margin-bottom:15px;border-radius:4px}
        .success{background:#d4edda;color:#155724}
        .error{background:#f8d7da;color:#721c24}
        h2{margin-bottom:20px}
    </style>
</head>
<body>
    <div class="nav">
        <a href="/">🏠 首页</a>
        <a href="/add">➕ 添加学生</a>
        <a href="/query">🔍 查询学生</a>
    </div>
    <div class="container">
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert {{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        {% block content %}{% endblock %}
    </div>
</body>
</html>
'''

# 首页
@app.route('/')
def index():
    students = Student.query.all()
    if students:
        total_score = sum(s.math + s.chinese + s.english + s.python for s in students)
        avg_total = round(total_score / len(students), 1)
        avg_math = round(sum(s.math for s in students) / len(students), 1)
        avg_chinese = round(sum(s.chinese for s in students) / len(students), 1)
        avg_english = round(sum(s.english for s in students) / len(students), 1)
        avg_python = round(sum(s.python for s in students) / len(students), 1)
    else:
        avg_total = avg_math = avg_chinese = avg_english = avg_python = 0
    
    content = '''
        <div class="stats">
            <div class="stat-card"><div class="stat-value">{{ students|length }}</div><div>学生总数</div></div>
            <div class="stat-card"><div class="stat-value">{{ avg_total }}</div><div>总分平均</div></div>
            <div class="stat-card"><div class="stat-value">{{ avg_math }}</div><div>数学平均</div></div>
            <div class="stat-card"><div class="stat-value">{{ avg_chinese }}</div><div>语文平均</div></div>
            <div class="stat-card"><div class="stat-value">{{ avg_english }}</div><div>英语平均</div></div>
            <div class="stat-card"><div class="stat-value">{{ avg_python }}</div><div>Python平均</div></div>
        </div>
        <a href="/add" class="btn-add">➕ 添加学生</a>
        <table>
            <thead>
                <tr><th>学号</th><th>姓名</th><th>性别</th><th>班级</th><th>数学</th><th>语文</th><th>英语</th><th>Python</th><th>总分</th><th>操作</th></tr>
            </thead>
            <tbody>
                {% for s in students %}
                <tr>
                    <td>{{ s.student_id }}</td>
                    <td>{{ s.name }}</td>
                    <td>{{ s.gender }}</td>
                    <td>{{ s.class_name or '' }}</td>
                    <td>{{ s.math }}</td>
                    <td>{{ s.chinese }}</td>
                    <td>{{ s.english }}</td>
                    <td>{{ s.python }}</td>
                    <td><b>{{ s.math + s.chinese + s.english + s.python }}</b></td>
                    <td>
                        <a href="/edit/{{ s.id }}" class="btn-edit">编辑</a>
                        <a href="/delete/{{ s.id }}" class="btn-del" onclick="return confirm('确定删除？')">删除</a>
                    </td>
                </tr>
                {% else %}
                <tr><td colspan="10" style="text-align:center">暂无学生，请点击上方按钮添加</td></tr>
                {% endfor %}
            </tbody>
        </table>
    '''
    return render_template_string(MAIN_TEMPLATE.replace('{% block content %}{% endblock %}', content), 
                                  students=students, avg_total=avg_total, avg_math=avg_math,
                                  avg_chinese=avg_chinese, avg_english=avg_english, avg_python=avg_python)

# 添加学生
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        sid = request.form['student_id']
        if Student.query.filter_by(student_id=sid).first():
            flash('学号已存在！', 'error')
            return redirect(url_for('add_student'))
        s = Student(
            student_id=sid,
            name=request.form['name'],
            gender=request.form['gender'],
            class_name=request.form['class_name']
        )
        db.session.add(s)
        db.session.commit()
        flash(f'学生 {s.name} 添加成功！', 'success')
        return redirect(url_for('edit_student', id=s.id))
    
    content = '''
        <h2>添加学生</h2>
        <form method="post">
            <div class="form-group"><label>学号 *</label><input type="text" name="student_id" required placeholder="例：2024001"></div>
            <div class="form-group"><label>姓名 *</label><input type="text" name="name" required placeholder="例：张三"></div>
            <div class="form-group"><label>性别</label><select name="gender"><option>男</option><option>女</option></select></div>
            <div class="form-group"><label>班级</label><input type="text" name="class_name" placeholder="例：软件工程1班"></div>
            <button type="submit">添加并录入成绩</button>
            <a href="/" style="margin-left:15px">返回首页</a>
        </form>
    '''
    return render_template_string(MAIN_TEMPLATE.replace('{% block content %}{% endblock %}', content))

# 编辑学生
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    s = Student.query.get_or_404(id)
    if request.method == 'POST':
        s.name = request.form['name']
        s.gender = request.form['gender']
        s.class_name = request.form['class_name']
        s.math = float(request.form.get('math', 0))
        s.chinese = float(request.form.get('chinese', 0))
        s.english = float(request.form.get('english', 0))
        s.python = float(request.form.get('python', 0))
        db.session.commit()
        flash('保存成功！', 'success')
        return redirect(url_for('index'))
    
    content = f'''
        <h2>编辑学生成绩 - {s.name}</h2>
        <form method="post">
            <div class="form-group"><label>姓名</label><input type="text" name="name" value="{s.name}" required></div>
            <div class="form-group"><label>性别</label>
                <select name="gender">
                    <option {'selected' if s.gender=='男' else ''}>男</option>
                    <option {'selected' if s.gender=='女' else ''}>女</option>
                </select>
            </div>
            <div class="form-group"><label>班级</label><input type="text" name="class_name" value="{s.class_name or ''}"></div>
            <div class="form-group"><label>数学</label><input type="number" name="math" value="{s.math}" step="1" min="0" max="100"></div>
            <div class="form-group"><label>语文</label><input type="number" name="chinese" value="{s.chinese}" step="1" min="0" max="100"></div>
            <div class="form-group"><label>英语</label><input type="number" name="english" value="{s.english}" step="1" min="0" max="100"></div>
            <div class="form-group"><label>Python</label><input type="number" name="python" value="{s.python}" step="1" min="0" max="100"></div>
            <button type="submit">保存修改</button>
            <a href="/" style="margin-left:15px">返回首页</a>
        </form>
    '''
    return render_template_string(MAIN_TEMPLATE.replace('{% block content %}{% endblock %}', content))

# 删除学生
@app.route('/delete/<int:id>')
def delete_student(id):
    s = Student.query.get_or_404(id)
    db.session.delete(s)
    db.session.commit()
    flash(f'已删除学生 {s.name}', 'success')
    return redirect(url_for('index'))

# 查询学生
@app.route('/query', methods=['GET', 'POST'])
def query_student():
    students = []
    keyword = ''
    if request.method == 'POST':
        keyword = request.form.get('keyword', '')
        if keyword:
            students = Student.query.filter(
                Student.student_id.contains(keyword) | Student.name.contains(keyword)
            ).all()
    
    content = f'''
        <h2>查询学生</h2>
        <form method="post" class="search-box">
            <input type="text" name="keyword" placeholder="输入学号或姓名" value="{keyword}">
            <button type="submit">搜索</button>
        </form>
        {f'<h3>搜索结果：共 {len(students)} 条</h3>' if keyword else ''}
        {'<table><thead><tr><th>学号</th><th>姓名</th><th>性别</th><th>班级</th><th>数学</th><th>语文</th><th>英语</th><th>Python</th><th>总分</th><th>操作</th></tr></thead><tbody>' + ''.join(f'<tr><td>{s.student_id}</td><td>{s.name}</td><td>{s.gender}</td><td>{s.class_name or ""}</td><td>{s.math}</td><td>{s.chinese}</td><td>{s.english}</td><td>{s.python}</td><td>{s.math + s.chinese + s.english + s.python}</td><td><a href="/edit/{s.id}" class="btn-edit">编辑</a></td></tr>' for s in students) + '</tbody></table>' if students and keyword else ('<div class="alert error">未找到相关学生</div>' if keyword else '')}
    '''
    return render_template_string(MAIN_TEMPLATE.replace('{% block content %}{% endblock %}', content))

if __name__ == '__main__':
    app.run(debug=True, port=5000)

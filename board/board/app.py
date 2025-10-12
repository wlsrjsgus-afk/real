from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://my_user:project1234@localhost/my_website'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'Qkrrhdvkt' 

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    nickname = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    school = db.Column(db.String(120), nullable=False)
    food = db.Column(db.String(120), nullable=False)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True) 
    title = db.Column(db.String(200), nullable=False) 
    content = db.Column(db.Text, nullable=False) 
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    author = db.relationship('User', backref=db.backref('posts', lazy=True))

with app.app_context():
    db.create_all()
@app.route('/')
def board():
    posts = Post.query.order_by(Post.id.desc()).all()
    logged_in = 'user_id' in session
    return render_template('board.html', posts=posts, logged_in=logged_in)

@app.route('/post/<int:post_id>')
def post_detail(post_id):
    post = Post.query.get_or_404(post_id)
    return render_template('post_detail.html', post=post)

@app.route('/register', methods=['POST', 'GET'])
def register():
    if request.method == 'POST':
        user_id = request.form.get('id')
        nickname = request.form.get('nickname')
        passwd = request.form.get('passwd')
        school = request.form.get('school')
        food = request.form.get('food')
        
        if User.query.filter_by(username=user_id).first() or User.query.filter_by(nickname=nickname).first():
            return "이미 존재하는 아이디 또는 닉네임입니다."

        hashed_password = generate_password_hash(passwd)
        new_user = User(username=user_id, nickname=nickname, password=hashed_password, school=school, food=food)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        user_id = request.form.get('id')
        passwd = request.form.get('passwd')
        user = User.query.filter_by(username=user_id).first()

        if user and check_password_hash(user.password, passwd):
            session['user_id'] = user.id
            session['nickname'] = user.nickname
            return redirect(url_for('board'))
        else:
            return "아이디 또는 비밀번호가 올바르지 않습니다."

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('board'))

@app.route('/write', methods=['POST', 'GET'])
def write():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        user_id = session['user_id']
        new_post = Post(title=title, content=content, user_id=user_id)
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for('board'))

    return render_template('write.html')

@app.route('/edit/<int:post_id>', methods=['GET', 'POST'])
def edit(post_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    post_to_edit = Post.query.get_or_404(post_id)

    if post_to_edit.user_id != session['user_id']:
        return "수정 권한이 없습니다."

    if request.method == 'POST':
        post_to_edit.title = request.form.get('title')
        post_to_edit.content = request.form.get('content')
        db.session.commit()
        return redirect(url_for('post_detail', post_id=post_id))

    return render_template('edit.html', post=post_to_edit)

@app.route('/delete/<int:post_id>')
def delete(post_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    post_to_delete = Post.query.get_or_404(post_id)

    if post_to_delete.user_id != session['user_id']:
        return "삭제 권한이 없습니다."

    db.session.delete(post_to_delete)
    db.session.commit()
    return redirect(url_for('board'))

@app.route('/find_id', methods=['POST', 'GET'])
def find_id():
    if request.method == 'POST':
        school_input = request.form.get('school')
        food_input = request.form.get('food')
        user = User.query.filter_by(school=school_input, food=food_input).first()
        found_username = user.username if user else None
        return render_template('find_id.html', found_username=found_username)
    return render_template('find_id.html')

@app.route('/find_wd', methods=['POST', 'GET'])
def find_wd():
    if request.method == 'POST':
        user_id_input = request.form.get('id')
        school_input = request.form.get('school')
        food_input = request.form.get('food')
        user = User.query.filter_by(username=user_id_input, school=school_input, food=food_input).first()
        
        if user:
            return redirect(url_for('reset_password', user_id=user.id))
        else:
            error_message = "입력한 정보와 일치하는 회원이 없습니다."
            return render_template('find_wd.html', error=error_message)
            
    return render_template('find_wd.html')

@app.route('/reset_password/<int:user_id>', methods=['GET', 'POST'])
def reset_password(user_id):
    if request.method == 'POST':
        new_password = request.form.get('new_password')
        user = User.query.get(user_id)
        hashed_password = generate_password_hash(new_password)
        user.password = hashed_password
        db.session.commit()
        return redirect(url_for('login'))
    
    return render_template('reset_password.html', user_id=user_id)

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('profile.html', user=user)

if __name__ == '__main__':
    app.run(debug=True)
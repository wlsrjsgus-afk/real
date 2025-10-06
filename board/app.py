from flask import Flask,render_template,request,redirect,url_for
app = Flask(__name__)

@app route('/')
def hello_world():
    return 'Hello, World!'

@app route('/register' methods=['POST','GET'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        passwd = request.form.get('passwd')
        print(f"ID={username}" "PW={passwd}")
        return redirect(url_for('success'))
    return render_template('register.html')
@app route('/success')
def success():
    return "회원가입이 완료되었습니다."


if __name__ == '__main__':
    app.run(debug=True)
    
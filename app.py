from flask import Flask,request,redirect,url_for,render_template,make_response
from datetime import datetime
app=Flask(__name__)
users={}
statements={}
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register',methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username=request.form['username']
        password=request.form['password']
        pinno=request.form['pinno']
        email_id=request.form['email_id']
        if username not in users and username not in statements:
            users[username]={'email_id':email_id,'password':password,'pinno':pinno,'Amount':0}
            statements[username]={'deposit':[],'withdraw':[]}
            return redirect(url_for('login'))
        else:
            return 'Username already existed'
    return render_template('register.html')

@app.route('/login' ,methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username=request.form['username']
        password=request.form['password']
        pinno=request.form['pinno']
        if username in users:
            if users[username]['password'] == password:
                if users[username]['pinno'] == pinno:
                    resp = make_response(redirect(url_for('dashboard')))
                    resp.set_cookie('username',username)
                    return resp
                    return redirect(url_for('dashboard'))
                else:
                    return 'Check your pinno'
            else:
                return 'Check your Password'
        else:
            return 'Check your username'      
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if request.cookies.get('username'):
        uname=request.cookies.get('username')
        return render_template('dashboard.html', uname=uname)

    else:
        return redirect(url_for('login'))

@app.route('/deposit',methods=['GET','POST'])
def deposit():
    if request.cookies.get('username'):
        if request.method=='POST':
            username=request.cookies.get('username')
            amount= int(request.form['amount'])
            if amount>0 :
                if amount<50000:
                    if amount%100 ==0:
                        users[username]['Amount']=users[username]['Amount']+amount
                        deposittime=datetime.now()  #generate current time
                        depositdata=(amount,deposittime)
                        statements[username]['deposit'].append(depositdata)
                        return redirect((url_for('balance')))
                    else:
                        return f'{amount} The amount should be multiple of 100'
                else:
                    return f'{amount} exceeded than 50k'
            else:
                return f'{amount} should > 0'                                                 
        return render_template('deposit.html')
    else:
      return redirect(url_for('login'))


@app.route('/withdraw',methods=['GET','POST'])
def withdraw():
    if request.cookies.get('username'):
        if request.method=='POST':
            username=request.cookies.get('username')
            amount=int(request.form['amount'])
            bal_amount=users[username]['Amount']
            if amount>0:
                if amount<=bal_amount:
                    if amount%100==0:
                        users[username]['Amount']=bal_amount-amount
                        withdrawtime=datetime.now()
                        withdrawdata=(amount,withdrawtime)
                        statements[username]['withdraw'].append(withdrawdata)
                        return redirect(url_for('balance'))
                    else:
                        return f'{amount} The amount should be multiple if 100'
                else:
                    return f'{amount} exceeded than balance amount'
            else:
                return f'{amount} should > 0'
        return render_template('withdraw.html')
    else:
        return redirect(url_for('login'))

@app.route('/balance')
def balance():
    if request.cookies.get('username'):
        username = request.cookies.get('username')
        balance_amount=users[username]['Amount']
        return render_template('balance.html',balance_amount=balance_amount)
    else:
        return redirect(url_for('login'))
    
@app.route('/statementsdata')
def statementsdata():
    if request.cookies.get('username'):
        username=request.cookies.get('username')
        deposit_statement=statements[username]['deposit']
        print(deposit_statement)
        withdraw_statement=statements[username]['withdraw']
        print(withdraw_statement)
        return render_template('statement.html',deposit_statement=deposit_statement,withdraw_statement=withdraw_statement)
    else:
        return redirect(url_for('login'))
    
@app.route('/user_update',methods=['GET','PUT'])
def user_update():
    if request.cookies.get('username'):
        if request.method == 'PUT':
            username = request.get_json()['username']
            newpassword = request.get_json()['password']
            newpinno = request.get_json()['pinno']
            newemail = request.get_json()['email']
            users[username]['password'] = newpassword
            users[username]['pinno'] = newpinno
            users[username]['email'] = newemail
            return ''
        return render_template('user_update.html')
    
@app.route('/logout')
def logout():
    if request.cookies.get('username'):
        resp=make_response(redirect(url_for('login')))
        resp.delete_cookie('username')
        return resp
    else:
        return 'Please login'
    
@app.route('/delete_account')
def delete_account():
    if request.cookies.get('username'):
        username = request.cookies.get('username')
        users.pop(username)
        resp=make_response(redirect(url_for('home')))
        resp.delete_cookie('username')
        return resp
    else:
        return 'Please Login to delete account'
       

app.run(use_reloader=True,debug=True)
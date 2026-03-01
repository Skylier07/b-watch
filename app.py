from flask import Flask, render_template, request, redirect, url_for, session, jsonify
# from authlib.integrations.flask_client import OAuth
# import random

app = Flask(__name__, template_folder='template')
app.secret_key = 'dev'

@app.route('/')
def index():
    # if 'user' in session:
    #     user = session.get('user')
    #     picture = user['picture']
    #     name = user['given_name']
    #     openid = user['sub']



    # return render_template('index.html', picture=picture, name=name)
    return render_template('index.html')

# else:
#     return redirect(url_for('userlogin'))


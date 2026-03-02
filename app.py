from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from gemini import chat_enrollment
from utility import extract_reply, top_20_reqs
# from authlib.integrations.flask_client import OAuth
# import random

app = Flask(__name__, template_folder='template')
app.secret_key = 'dev'

@app.route('/')
def index():
    if 'user' in session:
        user = session.get('user')
        picture = user['picture']
        name = user['given_name']
        openid = user['sub']



        return render_template('index.html', picture=picture, name=name)
    else:
        return render_template('index.html')

# else:
#     return redirect(url_for('userlogin'))



# Google Oauth
# CONF_URL = 'https://accounts.google.com/.well-known/openid-configuration'
# oauth = OAuth(app)
# oauth.register(
#     name='google',
#     server_metadata_url=CONF_URL,
#     client_kwargs={
#         'scope': 'openid email profile'
#     }
# )

# @app.route('/login')
# def login():
#     redirect_uri = url_for('auth', _external=True)
#     return oauth.google.authorize_redirect(redirect_uri)

# @app.route('/auth')
# def auth():
#     token = oauth.google.authorize_access_token()
#     userinfo=token['userinfo']
#     session['user'] = userinfo
#     save_user(userinfo)
#     return redirect('/')

# # CHANGE IT BACK TO HOME PAGE

# @app.route('/logout', methods=["POST", "GET"])
# def logout():
#     session.pop('user', None)
#     return redirect('/')


# @app.route('/user-login')
# def userlogin():
#     return render_template("login.html")

@app.route('/result')
def result():
    query = request.args.get('q', '')
    response = chat_enrollment(query, model="gemini-3-flash-preview")
    print(response)
    print("---------------------------------------")
    reply_dict = extract_reply(response)
    class_list = []
    classes = top_20_reqs(reply_dict, class_list)
    # GENERATE RESPONSE FOR WHY THESE ARE THE CLASSES CHOSEN
    return render_template('results.html', response= reply_dict.get("reasoning", "An issue occured while generating a response"), classes=classes)




if __name__ == '__main__':
    app.run(debug=True, port=5005)
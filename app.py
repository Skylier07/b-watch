import json
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from pymongo.errors import ServerSelectionTimeoutError, PyMongoError
from gemini import chat_enrollment
from utility import *
from rec import *
from config import MONGO_URI
from reqs import *



MONGO_URI= MONGO_URI

mongo_client = MongoClient(MONGO_URI)

db = mongo_client['class_planner']
user_collection = db['user']
class_collection = db['class']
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


Literary_and_Cultural_Analysis = [
    "AN N EA 10W",
    "AN N EA M75",
    "ART HIS 34",
    "ASIAN 40",
    "ASIA AM 30W",
    "CHIN 50",
    "CLASSIC 20",
    "CLASSIC 51B",
    "CLASSIC M75",
    "CLASSIC 88GE",
    "CLUSTER 10CW",
    "CLUSTER 20CW",
    "CLUSTER M27CW",
    "CLUSTER 60CW",
    "CLUSTER M71CW",
    "CLUSTER 73CW",
    "COM LIT 1B",
    "COM LIT 2DW",
    "COM LIT 4DW",
    "ENGL 10A",
    "ENGL 10C",
    "ENGL 11",
    "ENGL M50",
    "ENGL 60",
    "ENGCOMP 5W",
    "FILM TV 4",
    "FILM TV M50",
    "FRNCH 14",
    "ISLM ST M27CW",
    "ITALIAN 46",
    "JAPAN 70",
    "NR EAST 65",
    "PHILOS 2",
    "RUSSN 90A",
    "SCAND 40",
    "SCAND 60",
    "SLAVC 90",
    "SOC GEN M71CW",
    "SPAN 42"
]


Philosophical_and_Linguistic_Analysis = [
    "ASIAN 40",
    "CHIN 50",
    "CLUSTER 73CW",
    "ENGCOMP 6W",
    "ELTS 30",
    "HNRS 65W",
    "I E STD M70",
    "LING 1",
    "LING M4",
    "LING 20",
    "MCD BIO 60",
    "PHILOS 2",
    "PHILOS 4",
    "PHILOS 8",
    "PHILOS 21",
    "SLAVC 87",
    "SLAVC 90"
]

Visual_and_Performance_Arts_Analysis_and_Practice = [
    "AF AMER M116B",
    "ANTHRO 135S",
    "ART 31C",
    "ART HIS 26",
    "ART HIS 34",
    "ARTS ED 20",
    "C&EE ST 31",
    "CCAS M108A",
    "CLASSIC 51B",
    "CLUSTER 2CW",
    "CLUSTER 20CW",
    "CLUSTER 60CW",
    "ENGL M50",
    "ENGL 60",
    "ETHNMUS 5",
    "ETHNMUS 45",
    "ETHNMUS M108A",
    "ETHNMUS M110B",
    "FILM TV 4",
    "FILM TV 6A",
    "FILM TV 10A",
    "FILM TV M50",
    "FILM TV 113",
    "FILM TV 114",
    "GJ STDS M110B",
    "IRANIAN 35",
    "ITALIAN 46",
    "KOREA 80",
    "LGBTQS M137",
    "MSC IND 55",
    "MUSCLG 5",
    "MUSCLG 35",
    "MUSCLG 60",
    "MUSCLG M137",
    "SCAND 60",
    "SLAVC 90",
    "THEATER 103K"
]

Life_Sciences = [
    "ANTHRO 1",
    "ASTR 5",
    "BMD RES 1A",
    "CLUSTER M1CW",
    "CLUSTER 70CW",
    "CLUSTER M71CW",
    "CLUSTER M72CW",
    "CLUSTER 73CW",
    "CLUSTER 80CW",
    "COMM M72CW",
    "EPS SCI 15",
    "EPS SCI 17",
    "ENVIRON M1CW",
    "GEOG 2",
    "GEOG 5",
    "GEOG 7",
    "LIFESCI 7A",
    "LIFESCI 15",
    "LING 1",
    "NEUROSC 17",
    "Nursing 13",
    "PHYSCI 5",
    "PSYCTRY 79",
    "SOC GEN M71CW",
    "SOC GEN M72CW",
    "SOC GEN 102",
    "SOCIOL M72CW",
    "STATS 10",
    "STATS 13"
]

Physical_Sciences = [
    "ASTR 4",
    "ASTR 5",
    "A&O SCI 1",
    "A&O SCI 1L",
    "A&O SCI 2",
    "A&O SCI 2L",
    "A&O SCI 3",
    "A&O SCI 3L",
    "CHEM 14A",
    "CHEM 14B",
    "CHEM 14BE",
    "CHEM 14BL",
    "CHEM 20B",
    "CHEM 20L",
    "CLUSTER M1CW",
    "CLUSTER 2CW",
    "CLUSTER 70CW",
    "EPS SCI 13",
    "EPS SCI 15",
    "EPS SCI 17",
    "ENVIRON M1CW",
    "GEOG 1",
    "GEOG 5",
    "GEOG 7",
    "PHILOS 8",
    "Physics 1A",
    "Physics 1B",
    "Physics 1C",
    "Physics 1CH",
    "Physics 5A",
    "Physics 5B",
    "Physics 5C",
    "Physics 10",
    "STATS 10"
]

Historical_Analysis = [
    "AN N EA 10W",
    "AN N EA M75",
    "ANTHRO 2",
    "ARCH&UD 10B",
    "ASIA AM 10",
    "CHIN 50",
    "CLASSIC 20",
    "CLASSIC M75",
    "CLASSIC 88GE",
    "CLUSTER M1CW",
    "CLUSTER 2CW",
    "CLUSTER 10CW",
    "CLUSTER 20CW",
    "CLUSTER M27CW",
    "CLUSTER 60CW",
    "CLUSTER M71CW",
    "CLUSTER M72CW",
    "CLUSTER 80CW",
    "COMM M72CW",
    "ENVIRON M1CW",
    "ELTS M25",
    "ELTS 30",
    "FOOD ST M25",
    "HIST 1C",
    "HIST 3A",
    "HIST 8C",
    "HIST 9C",
    "HIST 10B",
    "HIST 13C",
    "Iranian 35",
    "ISLM ST M27CW",
    "ISLM ST CM107",
    "LBR STD 10",
    "LGBTQS M137",
    "MUSCLG M137",
    "RELIGN M107",
    "RUSSN 90A",
    "SOC GEN M71CW",
    "SOC GEN M72CW",
    "SOCIOL M72CW",
    "SPAN 44"
]

Social_Analysis = [
    "AM IND M10",
    "ANTHRO 2",
    "ANTHRO 4",
    "ANTHRO 135S",
    "ARTS ED 20",
    "C&EE ST 31",
    "CLUSTER M1CW",
    "CLUSTER 2CW",
    "CLUSTER 10CW",
    "CLUSTER 20CW",
    "CLUSTER M27CW",
    "CLUSTER 60CW",
    "CLUSTER M71CW",
    "CLUSTER M72CW",
    "CLUSTER 73CW",
    "CLUSTER 80CW",
    "COMM 10",
    "COMM M72CW",
    "EDUC 10",
    "EDUC 11",
    "EDUC 35",
    "ENGL 11",
    "ENVIRON M1CW",
    "ELTS M25",
    "ELTS 30",
    "FOOD ST M25",
    "GENDER 10",
    "GEOG 3",
    "GEOG 7",
    "GRNTLGY M108",
    "INF STD 30",
    "ISLM ST M27CW",
    "ISLM ST CM107",
    "ITALIAN 46",
    "KOREA 80",
    "LBR STD 10",
    "LGBTQS M137",
    "MUSCLG M137",
    "POL SCI 10",
    "POL SCI 20",
    "POL SCI 40",
    "POL SCI 50",
    "PUB AFF 10",
    "PUB AFF 30",
    "PUB AFF M130",
    "RELIGN M107",
    "SLAVC 87",
    "SOC WLF M108",
    "SOC GEN M71CW",
    "SOC GEN M72CW",
    "SOC GEN 102",
    "SOCIOL 1",
    "SOCIOL M72CW",
    "STATS 12",
    "THEATER 103K",
    "WL ARTS M23"
]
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
    print("dict identified")
    criteria = {"clarity": reply_dict['clarity'], "easiness":reply_dict['easiness'],  "workload":reply_dict['workload'], "helpfulness":reply_dict['helpfulness']}
    print(reply_dict)
    ge_needed = reply_dict['requirement']
    interest = reply_dict['interest']
    print("GE IDENTIFIED")
    print(ge_needed)
    
    class_list = []
    i=0
    while(ge_needed == None and i < 3):
        response = chat_enrollment(query, model="gemini-3-flash-preview")
        reply_dict = extract_reply(response)

        i+=1
    if(i==3):
        ge_needed = "Historical_Analysis"
    lst = globals()[ge_needed]
    print(lst)


    top_classes = filter_classes_by_rating(lst, criteria)

    print(top_classes)
    raw_classes = gemini_decision(interest, top_classes)
    print(raw_classes)
    # Parse JSON and extract course names into a simple list
    try:
        parsed = json.loads(raw_classes)
        if isinstance(parsed, list):
            classes = [
                item.get("course_name", item) if isinstance(item, dict) else item
                for item in parsed
            ]
        else:
            classes = []
    except (json.JSONDecodeError, TypeError):
        classes = []
    reasoning = gemini_reasoning(interest, criteria, classes)
    # Convert to objects for template (class_name for display)
    classes_for_template = [{"class_name": c} for c in classes]
    classes_for_template = get_detailed_class_objects(classes, class_collection)
    # try:
    #     classes_for_template = get_detailed_class_objects(classes_for_template, class_collection)
    # except (ServerSelectionTimeoutError, PyMongoError):
    #     return render_template('db_error.html'), 503
    print(classes_for_template[0]["professor"])
#     f = classes = [
#     {"class_name": "Biology 101", "professor": "Dr. Smith", "clarity": 4, "easiness": 3, "helpfulness": 5, "workload": 3},
#     {"class_name": "Calculus I", "professor": "Prof. Johnson", "clarity": 3, "easiness": 2, "helpfulness": 4, "workload": 4},
#     {"class_name": "World History", "professor": "Dr. Lee", "clarity": 5, "easiness": 4, "helpfulness": 5, "workload": 2},
#     {"class_name": "Chemistry 101", "professor": "Dr. Patel", "clarity": 2, "easiness": 2, "helpfulness": 3, "workload": 5},
#     {"class_name": "English Literature", "professor": "Prof. Davis", "clarity": 4, "easiness": 4, "helpfulness": 4, "workload": 3},
#     {"class_name": "Physics I", "professor": "Dr. Garcia", "clarity": 3, "easiness": 2, "helpfulness": 4, "workload": 4},
#     {"class_name": "Psychology 101", "professor": "Dr. Martinez", "clarity": 5, "easiness": 5, "helpfulness": 5, "workload": 2},
#     {"class_name": "Sociology", "professor": "Prof. Wilson", "clarity": 4, "easiness": 4, "helpfulness": 3, "workload": 3},
#     {"class_name": "Art History", "professor": "Dr. Anderson", "clarity": 5, "easiness": 4, "helpfulness": 4, "workload": 2},
#     {"class_name": "Computer Science 101", "professor": "Prof. Thomas", "clarity": 3, "easiness": 3, "helpfulness": 5, "workload": 4}
# ]
    # classes, reasoning = f, "reasonings"
    # GENERATE RESPONSE FOR WHY THESE ARE THE CLASSES CHOSEN
    return render_template('results.html', response=reasoning, classes=classes_for_template)






if __name__ == '__main__':
    app.run(debug=True, port=5005)
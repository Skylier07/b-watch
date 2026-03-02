from pymongo import MongoClient
from pymongo.errors import PyMongoError
import random
import requests
from bs4 import BeautifulSoup
from config import MONGO_URI
from reqs import *



MONGO_URI= MONGO_URI

mongo_client = MongoClient(MONGO_URI)

db = mongo_client['class_planner']
user_collection = db['user']
class_collection = db['class']

def save_class(class_id, subject, avail, ge_type):
    if(ge_type==None or ge_type==''):
        class_str = f"{subject} {class_id}"
        ge_type=consider_ge_reqs(class_str)
    
    class_data = {
        'class_id': class_id,
        'subject': subject,
        'avail': avail,
        'ge': ge_type
    }

    class_collection.update_one(
        {'class_id': class_id},
        {'$set': class_data},
        upsert=True
    )

def consider_ge_reqs(class_name:str):
    if(class_name in visual_and_performance_arts):
        return "visual_and_performance_arts"
    elif(class_name in philosophical_and_linguistic_analysis):
        return "philosophical_and_linguistic_analysis"
    elif(class_name in foundations_of_society_and_culture):
        return "foundations_of_society_and_culture"
    else:
        return "N/A"

def get_class(class_id):
    return class_collection.find_one({'class_id': class_id})


def save_user(userinfo):
    sub = userinfo['sub']
    pfp=userinfo['picture']
    user = user_collection.find_one({'openid': sub})
    name = userinfo['given_name']
    if not user:
        user_data = {
            'openid': sub,
            'pfp': pfp,
            'name': name,
            'correct': [],
            'wrong': [],
            'answered_difficulty': [],
            'correct_difficulty': [],
            'answered_domain': [],
            'correct_domain': []
        }
        result = user_collection.insert_one(user_data)
        count = user_collection.find_one({'id': "Userinfo"})
        count=count["users"]

        result = user_collection.update_one(
            {'id': "Userinfo"},
            {'$set': {
                'users': count+1,
            }}
        )
    else:
        result = user_collection.update_one(
            {'openid': sub},
            {'$set': {
                'pfp': pfp,
                'name': name
            }}
        )


def get_info():
        data = user_collection.find_one({'id': "Userinfo"})
        u_count=data["users"]
        a_count=data['answered']
        return u_count, a_count


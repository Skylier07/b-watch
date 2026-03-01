from pymongo import MongoClient
from pymongo.errors import PyMongoError
import random
import requests
from bs4 import BeautifulSoup



MONGO_URI= "mongodb+srv://Skylier:Eason3290@cluster0.itxpiji.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

mongo_client = MongoClient(MONGO_URI)

db = mongo_client['class_planner']
user_collection = db['user']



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


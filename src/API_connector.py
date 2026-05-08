import json
import os

import requests
from dotenv import set_key

from src.config import ROOT_DIR


class HH_API_Connector:
    """Класс для получения данных с API Head Hunter"""

    def __init__(self, user_agent, client_id, client_secret, path_to_env):
        self.__json_file = ROOT_DIR/ 'data' / 'hh_data.json'
        self.user_agent = user_agent
        self.base_url = "https://api.hh.ru"
        self.auth_url = "https://hh.ru/oauth/token"
        self.headers = {
            "User-Agent": user_agent,
            "Content-Type": "application/x-www-form-urlencoded"
        }
        self.data = {
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "client_credentials"
        }
        self.access_token = None
        self.path_to_env = path_to_env

    def get_access_token(self):
        response = requests.post(self.auth_url, headers=self.headers, data=self.data)
        if response.status_code == 200:
            self.access_token = response.json().get('access_token')
            set_key(self.path_to_env, 'access_token', self.access_token)
            return self.access_token
        else:
            raise Exception(f"Ошибка токена: {response.status_code}")

    def get_hh_data(self, endpoint='/vacancies'):
        """Получение данных с API HH"""

        self.access_token = os.getenv('access_token')
        if not self.access_token:
            self.get_access_token()

        headers = {
            "User-Agent": self.user_agent,
            "Authorization": f"Bearer {self.access_token}"
        }

        response = requests.get(f"{self.base_url}{endpoint}", headers=headers)
        return response.json()

    def get_json_hh_data(self):
        with open(self.__json_file, 'w', encoding='utf-8') as jf:
            json.dump(self.get_hh_data(), jf, ensure_ascii=False, indent=4)
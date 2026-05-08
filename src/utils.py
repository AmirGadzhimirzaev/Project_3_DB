import json
import os.path

import psycopg2

from src.config import ROOT_DIR, db_name, config
from src.db_manager import DBManager


class DataBaseCreator:
    """Класс для создания DB с таблицами 'employer' и 'vacancies'."""

    def __init__(self, dbase_name, params):
        self.dbase_name = dbase_name
        self.params = params

    def create_database(self):
        conn = psycopg2.connect(dbname='postgres', **self.params)
        conn.autocommit = True
        cur = conn.cursor()

        cur.execute(f'DROP DATABASE IF EXISTS {self.dbase_name}')
        cur.execute(f'CREATE DATABASE {self.dbase_name}')

        cur.close()
        conn.close()

        conn = psycopg2.connect(dbname=self.dbase_name, **self.params)
        conn.autocommit = True

        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE employers (
                    employer_id SERIAL PRIMARY KEY,
                    name VARCHAR(255),
                    alternate_url TEXT,
                    trusted BOOLEAN
                );
            """)

        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE vacancies (
                    employer int REFERENCES employers(employer_id),
                    vacancy_id SERIAL PRIMARY KEY,
                    name VARCHAR(255),
                    area_name VARCHAR(255),
                    salary_from INTEGER,
                    salary_to INTEGER,
                    salary_currency VARCHAR(25),
                    type_name VARCHAR(25),
                    snippet_requirement TEXT,
                    snippet_responsibility TEXT,
                    alternate_url TEXT
                );
            """)

        conn.commit()
        conn.close()


class DataBaseSaver:
    """Класс для сохранения данных в DB с таблицами 'employer' и 'vacancies'."""

    def __init__(self, data, dbase_name, params):
        if data and os.path.exists(data) and os.path.getsize(data) > 0:
            self.data = data
        else:
            self.data = ROOT_DIR / 'data' / 'hh_vacancies_sample.json'
        self.dbase_name = dbase_name
        self.params = params

    def save_data_to_database(self):
        conn = psycopg2.connect(dbname=self.dbase_name, **self.params)
        with open(self.data, encoding='utf-8') as f:
            hh_data = json.load(f)

        with conn.cursor() as cur:
            for data in hh_data['items']:
                employer_name = data["employer"]["name"]
                employer_alternate_url = data["employer"]["alternate_url"]
                employer_trusted = data["employer"]["trusted"]
                cur.execute(
                    """
                    INSERT INTO employers (name, alternate_url, trusted)
                    VALUES (%s, %s, %s)
                    RETURNING employer_id
                    """,
                    (employer_name, employer_alternate_url, employer_trusted)
                )
                employer_id = cur.fetchone()[0]
                vacancy_name = data['name']
                vacancy_area = data['area']['name']
                vacancy_salary_from = data['salary'].get('from', 0) if data['salary'] is not None else None
                vacancy_salary_to = data['salary'].get('to', 0) if data['salary'] is not None else None
                vacancy_salary_currency = data['salary'].get('currency', 0) if data['salary'] is not None else None
                vacancy_type_name = data['type']['name']
                vacancy_snippet_requirement = data['snippet']['requirement']
                vacancy_snippet_responsibility = data['snippet']['responsibility']
                vacancy_alternate_url = data['alternate_url']
                cur.execute(
                    """
                    INSERT INTO vacancies (employer, name, area_name, salary_from, salary_to,
                    salary_currency, type_name, snippet_requirement, snippet_responsibility, alternate_url)
                    VALUES (%s, %s, %s, COALESCE(%s, 0), COALESCE(%s, 0), COALESCE(%s, ''), %s, %s, %s, %s)
                    """,
                    (employer_id, vacancy_name, vacancy_area, vacancy_salary_from, vacancy_salary_to,
                     vacancy_salary_currency, vacancy_type_name, vacancy_snippet_requirement,
                     vacancy_snippet_responsibility, vacancy_alternate_url)
                )
        conn.commit()
        conn.close()


def user_interaction():
    db_manager_keys = {}

    try:
        DataBaseCreator(db_name, config()).create_database()
        DataBaseSaver(None, db_name, config()).save_data_to_database()
        db_manager = DBManager(db_name, config())
        db_manager_keys = {
            '1': lambda: db_manager.get_companies_and_vacancies_count(),
            '2': lambda: db_manager.get_all_vacancies(),
            '3': lambda: db_manager.get_avg_salary(),
            '4': lambda: db_manager.get_vacancies_with_higher_salary(),
            '5': lambda: db_manager.get_vacancies_with_keyword(input("Введите слово: "))
        }
    except Exception as e:
        print(f"Возникла не предвиденная ошибка: {e}")

    user_greetings = ("Здравствуйте, вы находитесь в приложении для работы с Базой Данных в которой содержится"
                      " данные о работодателях и вакансиях с сайта hh.ru.")
    user_choice = """
    Что вы хотите получить (введите номер варианта):
        1. Список всех компаний и количество вакансий у каждой компании.
        2. Список всех вакансий с указанием названия компании, названия вакансии и зарплаты и ссылки на вакансию.
        3. Среднюю зарплату по вакансиям.
        4. Список всех вакансий, у которых зарплата выше средней по всем вакансиям.
        5. Список всех вакансий, в названии которых содержатся переданные в метод слова, например 'python'.
        'n'. Выход из приложения.
    """
    answer = 'y'

    print(user_greetings + user_choice)
    while answer != 'n':
        if answer in ['1', '2', '3', '4', '5', 'y']:
            answer = input('Ваш ответ: ').lower()
            if answer in db_manager_keys:
                print(db_manager_keys[answer]())
        else:
            print('Неверный ввод, введите цифру имеющихся вариантов.')
            answer = 'y'

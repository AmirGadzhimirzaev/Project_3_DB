import psycopg2


class DBManager:
    """Класс для работы с DB"""

    def __init__(self, db_name, params):
        self.db_name = db_name
        self.params = params

    def get_companies_and_vacancies_count(self) -> list[tuple]:
        """Функция возвращает кол-во компаний и кол-во вакансий по каждой компании."""

        if self.db_name:
            with psycopg2.connect(dbname=self.db_name, **self.params) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT e.name, COUNT(v.name) as vacancies_count
                        FROM vacancies v
                        LEFT JOIN employers e ON v.employer = e.employer_id
                        GROUP BY e.name;
                    """)

                    return cur.fetchall()

    def get_all_vacancies(self):
        """Функция получает список всех вакансий с указанием названия компании, названия вакансии и зарплаты и ссылки на вакансию."""

        if self.db_name:
            with psycopg2.connect(dbname=self.db_name, **self.params) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT e.name, v.name, v.salary_from, v.salary_to, v.alternate_url
                        FROM vacancies v
                        LEFT JOIN employers e ON v.employer = e.employer_id;
                    """)

                    return cur.fetchall()

    def get_avg_salary(self):
        """Функция получает среднюю зарплату по вакансиям."""

        if self.db_name:
            with psycopg2.connect(dbname=self.db_name, **self.params) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                                SELECT v.name, AVG((v.salary_from + v.salary_to) / 2)::INTEGER AS avg_salary 
                                FROM vacancies v
                                GROUP BY v.name;
                            """)

                    return cur.fetchall()

    def get_vacancies_with_higher_salary(self):
        """Функция получает список всех вакансий, у которых зарплата выше средней по всем вакансиям."""

        if self.db_name:
            with psycopg2.connect(dbname=self.db_name, **self.params) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                                SELECT v1.name, (v1.salary_from + v1.salary_to) / 2 
                                FROM vacancies v1
                                WHERE (v1.salary_from + v1.salary_to) / 2 > (
                                SELECT AVG((v2.salary_from + v2.salary_to) / 2) 
                                FROM vacancies v2
                                WHERE v2.name = v1.name);
                            """)

                    return cur.fetchall()

    def get_vacancies_with_keyword(self, key_word):
        """Функция получает список всех вакансий, в названии которых содержатся переданные в метод слова."""

        if self.db_name:
            with psycopg2.connect(dbname=self.db_name, **self.params) as conn:
                with conn.cursor() as cur:
                    cur.execute(f"""
                                SELECT * 
                                FROM vacancies 
                                WHERE LOWER(name) 
                                LIKE LOWER('%{key_word}%');
                            """)

                    return cur.fetchall()

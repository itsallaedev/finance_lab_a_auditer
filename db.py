import pymysql
import config


def get_connection(role):
    user, password = config.DB_CREDENTIALS[role]
    return pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=user,
        password=password,
        database=config.DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
    )


def lire(role, sql, params=None):
    conn = get_connection(role)
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()


def ecrire(role, sql, params=None):
    conn = get_connection(role)
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            conn.commit()
            return cur.lastrowid
    finally:
        conn.close()

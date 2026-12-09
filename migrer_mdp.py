import pymysql
import bcrypt
import config

conn = pymysql.connect(
    host=config.DB_HOST, port=config.DB_PORT,
    user=config.DB_CREDENTIALS["admin"][0],
    password=config.DB_CREDENTIALS["admin"][1],
    database=config.DB_NAME, cursorclass=pymysql.cursors.DictCursor,
)
with conn.cursor() as cur:
    cur.execute("SELECT id, mot_de_passe FROM utilisateurs")
    for ligne in cur.fetchall():
        if not ligne["mot_de_passe"].startswith("$2b$"):
            nouveau = bcrypt.hashpw(ligne["mot_de_passe"].encode(), bcrypt.gensalt()).decode()
            cur.execute("UPDATE utilisateurs SET mot_de_passe = %s WHERE id = %s", (nouveau, ligne["id"]))
    conn.commit()
conn.close()
print("Migration terminée.")

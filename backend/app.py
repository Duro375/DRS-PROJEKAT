from flask import Flask
from peewee import PostgresqlDatabase

app = Flask(__name__)

DB_HOST="aws-0-eu-central-1.pooler.supabase.com"
DB_PORT=5432
DB_NAME="postgres"
DB_USER="postgres.yivdkllmvoixgvhrofuj"
DB_PASSWORD="Nebojsapr17."

db = PostgresqlDatabase(
    DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    sslmode="require",
)


@app.before_request
def otvori_konekciju():
    db.connect(reuse_if_open=True)

@app.teardown_request
def zatvori_konekciju(greska):
    if not db.is_closed():
        db.close()


@app.route("/api/test")
def testRuta():
    res = db.execute_sql('SELECT number FROM "Test"')
    brojevi = [int(red[0]) for red in res.fetchall()]
    return {"test": brojevi}

@app.route("/")
def defaultRuta():
    return "halooooooooooo"

if __name__ == '__main__':
    app.run()
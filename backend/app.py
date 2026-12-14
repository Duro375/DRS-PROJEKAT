import os
from dotenv import load_dotenv
from pathlib import Path
from flask import Flask
from flask import request
from peewee import PostgresqlDatabase
import cloudinary
import cloudinary.uploader
import cloudinary.api

app = Flask(__name__)
load_dotenv(Path(__file__).with_name("secrets.env"))

db = PostgresqlDatabase(
    os.environ["DB_NAME"],
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.environ["DB_PORT"]),
    sslmode="require",
)

cloudinary.config(
    cloud_name=os.environ["CLOUD_NAME"],
    api_key=os.environ["API_KEY"],
    api_secret=os.environ["API_SECRET"],
    secure=True,
)

@app.before_request
def otvori_konekciju():
    db.connect(reuse_if_open=True)

@app.teardown_request
def zatvori_konekciju(greska):
    if not db.is_closed():
        db.close()

@app.route("/api/upload", methods=["POST"])
def upload():
    fajl = request.files.get("slika")

    if not fajl:
        return {"greska": "Slika nije poslata"}, 400

    rezultat = cloudinary.uploader.upload(fajl)

    idSlike = rezultat["public_id"] #ovo ide u bazu
    urlSlike = rezultat["secure_url"]

    return {"image_url": urlSlike}, 201

@app.route("/api/testImage")
def testImageRuta():
    url = cloudinary.CloudinaryImage("samples/animals/three-dogs").build_url(secure=True);
    return {"image_url": url}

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
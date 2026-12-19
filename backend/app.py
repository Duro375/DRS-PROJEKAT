import os
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime

from flask import Flask, g
from flask import request
from flask_jwt_extended import JWTManager

from sqlalchemy import URL, create_engine, select
from sqlalchemy.orm import sessionmaker

import cloudinary
import cloudinary.uploader

import redis

from Models.testModel import Test

from Controllers.authController import create_auth_blueprint
from Controllers.adminController import create_admin_blueprint

from Services.authService import AuthService

from Repositories.adminRepo import AdminRepository
from Repositories.authRepo import AuthRepository

load_dotenv(Path(__file__).with_name("secrets.env"))   # lokalno
load_dotenv("/etc/secrets/secrets.env")                # za render

# ovo za resis, db i cloudinary treba u posebne fajlove ali mrzi da menjam putanje za os.environ

# za bazu, koristi se sqlalchemy
url = URL.create(
    "postgresql+psycopg2",
    username=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.environ["DB_PORT"]),
    database=os.environ["DB_NAME"],
    query={"sslmode": "require"},
)
engine = create_engine(url, pool_pre_ping=True)
# sessionLocal se koristi da bude kao jedna sessija nad bazom po zahtevu
SessionLocal = sessionmaker(bind=engine)

# za cloudinary
cloudinary.config(
    cloud_name=os.environ["CLOUD_NAME"],
    api_key=os.environ["CLOUD_API_KEY"],
    api_secret=os.environ["CLOUD_API_SECRET"],
    secure=True,
)

# za redis
rdb = redis.Redis(
    host=os.environ["REDIS_HOST"],
    port=int(os.environ["REDIS_PORT"]),
    decode_responses=True,
    username=os.environ["REDIS_USERNAME"],
    password=os.environ["REDIS_PASSWORD"],
)

# za flask app
app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ["JWT_SECRET_KEY"]
JWTManager(app)

# kontrola sessija nad bazom, jedna sesija po zahtevu
def get_db():
    if "db" not in g:
        g.db = SessionLocal()
    return g.db

@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()

# dodatne funkcije za controlere
def get_auth_service():
    return AuthService(AuthRepository(get_db()))

def get_admin_repository():
    return AdminRepository(get_db())

# registracija ruta
app.register_blueprint(create_auth_blueprint(get_auth_service,rdb))
app.register_blueprint(create_admin_blueprint(rdb, get_admin_repository))





# primer upload slike
@app.route("/api/upload", methods=["POST"])
def upload():
    fajl = request.files.get("slika")

    if not fajl:
        return {"greska": "Image was not provided"}, 400

    rezultat = cloudinary.uploader.upload(fajl)

    idSlike = rezultat["public_id"] #ovo ide u bazu
    urlSlike = rezultat["secure_url"] #ovo se vraca klijentu da ima sliku

    return {"image_url": urlSlike}, 201

# primer skidanja slike
@app.route("/api/testImage")
def testImageRuta():
    url = cloudinary.CloudinaryImage("samples/animals/three-dogs").build_url(secure=True);
    return {"image_url": url}

# primer sqlalchemy select number from Test tabele i redis
@app.route("/api/test")
def testRuta():
    #primer za redis, postavljnanje kljuca koji istice za ex=10s, ako vec ne postoji
    if rdb.get("pristup") is None:
        rdb.set("pristup", datetime.now().isoformat(), ex=10)

    #primer upita nad bazom
    with SessionLocal() as session:
        brojevi = session.scalars(select(Test.number)).all()
    
    return {"test": list(brojevi)}

@app.route("/")
def defaultRuta():
    return "halooooooooooo"

if __name__ == '__main__':
    app.run()
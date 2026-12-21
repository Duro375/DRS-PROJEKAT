import os
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime

from flask_sock import Sock
from flask import Flask, g
from flask import request
from flask_jwt_extended import JWTManager

from sqlalchemy import URL, create_engine, select
from sqlalchemy.orm import sessionmaker

import cloudinary
import cloudinary.uploader

import redis

from Help.emailManager import EmailManager

from Models.testModel import Test

from Controllers.authController import create_auth_blueprint
from Controllers.adminController import create_admin_blueprint
from Controllers.commentController import create_comment_blueprint
from Controllers.favoriteTrailController import create_favorite_trail_blueprint
from Controllers.ratingController import create_rating_blueprint
from Controllers.trailController import create_trail_blueprint
from Controllers.requestController import create_request_blueprint

from Services.authService import AuthService
from Services.commentService import CommentService
from Services.favoriteTrailService import FavoriteTrailService
from Services.ratingService import RatingService
from Services.tagService import TagService
from Services.trailService import TrailService

from Repositories.adminRepo import AdminRepository
from Repositories.authRepo import AuthRepository
from Repositories.commentRepo import CommentRepository
from Repositories.favoriteTrailRepo import FavoriteTrailRepository
from Repositories.ratingRepo import RatingRepository
from Repositories.tagRepo import TagRepository
from Repositories.trailRepo import TrailRepository

load_dotenv(Path(__file__).with_name("secrets.env"))   # lokalno
load_dotenv("/etc/secrets/secrets.env")                # za render

# ovo za resis, db i cloudinary treba u posebne fajlove ali mrzi da menjam putanje za os.environ


#primer slanja
#sender = EmailManager()
#print("saljem")
#sender.send("Heloooooooooooooo", "sta ima lololoollo", ["nnebojsa26@gmail.com"])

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

# za sockets
sock = Sock(app)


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

def get_comment_service():
    return CommentService(CommentRepository(get_db()), TrailRepository(get_db()))

def get_favorite_trail_service():
    return FavoriteTrailService(FavoriteTrailRepository(get_db()), TrailRepository(get_db()))

def get_rating_service():
    return RatingService(RatingRepository(get_db()), TrailRepository(get_db()))

def get_tag_service():
    return TagService(TagRepository(get_db()))

def get_trail_service():
    return TrailService(TrailRepository(get_db()), TagRepository(get_db()))

def get_admin_repository():
    return AdminRepository(get_db())

# registracija ruta
app.register_blueprint(create_auth_blueprint(get_auth_service,rdb))
app.register_blueprint(create_admin_blueprint(rdb, get_admin_repository))
app.register_blueprint(create_trail_blueprint(rdb, get_trail_service, get_tag_service))
app.register_blueprint(create_rating_blueprint(rdb, get_rating_service))
app.register_blueprint(create_favorite_trail_blueprint(rdb, get_favorite_trail_service))
app.register_blueprint(create_comment_blueprint(rdb, get_comment_service))
app.register_blueprint(
    create_request_blueprint(rdb, sock, get_admin_repository)
)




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
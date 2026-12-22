import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv("/etc/secrets/secrets.env")                             # for render
load_dotenv("secrets.env")                                          # for local

from flask_sock import Sock
from flask import Flask
from flask_jwt_extended import JWTManager

from Help.databaseManager import get_db, close_db
from Help.redisDB import rdb
import Help.cloudinaryCFG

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



# za flask app
app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ["JWT_SECRET_KEY"]
JWTManager(app)

# za sockets
sock = Sock(app)


app.teardown_appcontext(close_db)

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
app.register_blueprint(create_request_blueprint(rdb, sock, get_admin_repository))

if __name__ == '__main__':
    app.run()
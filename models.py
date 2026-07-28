from peewee import *
import datetime
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

db_path = os.path.join(BASE_DIR, 'events.db')

db = SqliteDatabase(db_path)

class BaseModel(Model):
    class Meta:
        database = db

class User(BaseModel):
    username = CharField(unique=True)
    email = CharField(unique=True)
    password_hash = CharField()
    is_admin = BooleanField(default=False)

class Category(BaseModel):
    name = CharField(unique=True)

class Event(BaseModel):
    title = CharField()
    description = TextField()
    date_time = DateTimeField()
    location = CharField()
    category = ForeignKeyField(Category, backref="events")
    organizer = ForeignKeyField(User, backref="organized_events")
    max_participants = IntegerField(null=True)

class Registration(BaseModel):
    user = ForeignKeyField(User, backref="registrations")
    event = ForeignKeyField(Event, backref="registrations")
    registation_date = DateTimeField(default=datetime.datetime.now)

    class Meta:
        indexes = (
            (('user', 'event'), True),
        )
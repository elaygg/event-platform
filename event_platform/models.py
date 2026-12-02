import datetime

from peewee import (
    BooleanField,
    CharField,
    DateTimeField,
    ForeignKeyField,
    IntegerField,
    Model,
    SqliteDatabase,
    TextField,
)

# The database file path is not known yet: create_app() passes it via db.init(...)
db = SqliteDatabase(None)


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
    registration_date = DateTimeField(default=datetime.datetime.now)

    class Meta:
        indexes = ((("user", "event"), True),)

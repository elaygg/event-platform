from models import db, User, Category, Event, Registration
from werkzeug.security import generate_password_hash
import datetime

def initialize_database():
    db.connect()
    db.create_tables([User, Category, Event, Registration])

    cat, created = Category.get_or_create(name='Education')

    if not User.select().where(User.username == 'admin').exists():
        admin = User.create(
            username = 'admin',
            email = 'admin@novaims.pt',
            password_hash = generate_password_hash('admin123'),
            is_admin = True
        )
        print("Administrator created: admin / admin123")
    else:
        admin = User.get(User.username == 'admin')

    if not Event.select().exists():
        Event.create(
            title = 'Flask Bootcamp',
            description = 'Learn Flask in 3 days!',
            date_time = datetime.datetime(2026, 5, 10, 14, 0),
            location = 'Online',
            category = cat,
            organizer = admin,
            max_participants = 50
        )
        print("Test event created!")

    db.close()
    print("Database successfully initialized!")



if __name__ == '__main__':
    initialize_database()
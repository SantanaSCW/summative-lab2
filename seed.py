from server.config import create_app, db
from server.models import User, Note
from faker import Faker
import random

fake = Faker()
app = create_app()

with app.app_context():
    print("Clearing out old records...")
    db.drop_all()
    db.create_all()

    print("Generating demo users...")
    users_list = []
    for _ in range(5):
        user = User(username=fake.user_name())
        user.password_hash = "password123"
        db.session.add(user)
        users_list.append(user)
    
    db.session.commit()

    print("Generating context notes...")
    categories = ['Work', 'Personal', 'Fitness', 'Study', 'Finance']
    for user in users_list:
        for _ in range(12):  # Ensure enough items are populated to verify pagination works!
            note = Note(
                title=fake.sentence(nb_words=4),
                content=fake.paragraph(nb_sentences=3),
                category=random.choice(categories),
                is_pinned=random.choice([True, False]),
                user_id=user.id
            )
            db.session.add(note)
            
    db.session.commit()
    print("Database seeding completed successfully!")
from server.app import app, db
from server.models import Episode, Guest, Appearance

def seed_data():
    with app.app_context():
        # Clear existing data
        Appearance.query.delete()
        Episode.query.delete()
        Guest.query.delete()
        db.session.commit()

        # Create Episodes
        episode1 = Episode(date="1/11/99", number=1)
        episode2 = Episode(date="1/12/99", number=2)

        # Create Guests
        guest1 = Guest(name="Michael J. Fox", occupation="actor")
        guest2 = Guest(name="Sandra Bernhard", occupation="Comedian")
        guest3 = Guest(name="Tracey Ullman", occupation="television actress")

        # Add to session
        db.session.add_all([episode1, episode2, guest1, guest2, guest3])
        db.session.commit()

        # Create Appearances
        appearance1 = Appearance(rating=4, episode=episode1, guest=guest1)
        appearance2 = Appearance(rating=5, episode=episode2, guest=guest3)

        db.session.add_all([appearance1, appearance2])
        db.session.commit()
        print("Seed data inserted successfully.")

if __name__ == "__main__":
    seed_data()

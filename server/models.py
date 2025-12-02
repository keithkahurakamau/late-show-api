from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates
from sqlalchemy_serializer import SerializerMixin

db = SQLAlchemy()

class Episode(db.Model, SerializerMixin):
    __tablename__ = 'episodes'

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String, nullable=False)
    number = db.Column(db.Integer, nullable=False)

    # Relationship: One Episode has many Appearances
    # cascade='all, delete-orphan' ensures appearances are deleted if the episode is deleted
    appearances = db.relationship('Appearance', back_populates='episode', cascade='all, delete-orphan')

    # Serialization rules: Exclude the back-reference to 'episode' from appearances to avoid recursion
    serialize_rules = ('-appearances.episode',)

class Guest(db.Model, SerializerMixin):
    __tablename__ = 'guests'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    occupation = db.Column(db.String, nullable=False)

    # Relationship: One Guest has many Appearances
    appearances = db.relationship('Appearance', back_populates='guest', cascade='all, delete-orphan')

    # Serialization rules: Exclude the back-reference to 'guest' from appearances
    serialize_rules = ('-appearances.guest',)

class Appearance(db.Model, SerializerMixin):
    __tablename__ = 'appearances'

    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)

    episode_id = db.Column(db.Integer, db.ForeignKey('episodes.id'), nullable=False)
    guest_id = db.Column(db.Integer, db.ForeignKey('guests.id'), nullable=False)

    # Relationships: Belongs to Episode and Guest
    episode = db.relationship('Episode', back_populates='appearances')
    guest = db.relationship('Guest', back_populates='appearances')

    # Serialization rules: Exclude the lists of appearances from the related objects to avoid recursion
    serialize_rules = ('-episode.appearances', '-guest.appearances')

    @validates('rating')
    def validate_rating(self, key, rating):
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            raise ValueError('Rating must be between 1 and 5 inclusive.')
        return rating
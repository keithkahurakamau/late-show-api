import pytest
from server.models import Episode, Guest, Appearance, db
from sqlalchemy.exc import IntegrityError

def test_create_episode(app):
    episode = Episode(date="1/1/2023", number=1)
    db.session.add(episode)
    db.session.commit()
    assert episode.id is not None

def test_create_guest(app):
    guest = Guest(name="Test Guest", occupation="Comedian")
    db.session.add(guest)
    db.session.commit()
    assert guest.id is not None

def test_create_appearance_valid_rating(app):
    episode = Episode(date="1/1/2023", number=1)
    guest = Guest(name="Test Guest", occupation="Comedian")
    db.session.add_all([episode, guest])
    db.session.commit()

    appearance = Appearance(rating=5, episode=episode, guest=guest)
    db.session.add(appearance)
    db.session.commit()
    assert appearance.id is not None

def test_create_appearance_invalid_rating(app):
    episode = Episode(date="1/1/2023", number=1)
    guest = Guest(name="Test Guest", occupation="Comedian")
    db.session.add_all([episode, guest])
    db.session.commit()

    with pytest.raises(ValueError):
        appearance = Appearance(rating=6, episode=episode, guest=guest)
        db.session.add(appearance)
        db.session.commit()

def test_cascade_delete_episode(app):
    episode = Episode(date="1/1/2023", number=1)
    guest = Guest(name="Test Guest", occupation="Comedian")
    db.session.add_all([episode, guest])
    db.session.commit()

    appearance = Appearance(rating=5, episode=episode, guest=guest)
    db.session.add(appearance)
    db.session.commit()
    appearance_id = appearance.id

    db.session.delete(episode)
    db.session.commit()

    assert Appearance.query.get(appearance_id) is None

def test_cascade_delete_guest(app):
    episode = Episode(date="1/2/2023", number=2)
    guest = Guest(name="Test Guest 2", occupation="Comedian")
    db.session.add_all([episode, guest])
    db.session.commit()

    appearance = Appearance(rating=4, episode=episode, guest=guest)
    db.session.add(appearance)
    db.session.commit()
    appearance_id = appearance.id

    db.session.delete(guest)
    db.session.commit()

    assert Appearance.query.get(appearance_id) is None

def test_appearance_rating_edge_values(app):
    episode = Episode(date="1/3/2023", number=3)
    guest = Guest(name="Edge Tester", occupation="Tester")
    db.session.add_all([episode, guest])
    db.session.commit()

    # Test rating lower bound
    appearance_low = Appearance(rating=1, episode=episode, guest=guest)
    db.session.add(appearance_low)
    db.session.commit()
    assert appearance_low.id is not None

    # Test rating upper bound
    appearance_high = Appearance(rating=5, episode=episode, guest=guest)
    db.session.add(appearance_high)
    db.session.commit()
    assert appearance_high.id is not None

def test_appearance_rating_invalid_type(app):
    episode = Episode(date="1/4/2023", number=4)
    guest = Guest(name="Type Tester", occupation="Tester")
    db.session.add_all([episode, guest])
    db.session.commit()

    import pytest

    with pytest.raises(Exception):
        appearance = Appearance(rating="bad", episode=episode, guest=guest)
        db.session.add(appearance)
        db.session.commit()

def test_appearance_invalid_rating_low(app):
    episode = Episode(date="1/5/2023", number=5)
    guest = Guest(name="Low Rating", occupation="Tester")
    db.session.add_all([episode, guest])
    db.session.commit()

    import pytest

    with pytest.raises(ValueError):
        appearance = Appearance(rating=0, episode=episode, guest=guest)
        db.session.add(appearance)
        db.session.commit()

def test_appearance_invalid_rating_high(app):
    episode = Episode(date="1/6/2023", number=6)
    guest = Guest(name="High Rating", occupation="Tester")
    db.session.add_all([episode, guest])
    db.session.commit()

    import pytest

    with pytest.raises(ValueError):
        appearance = Appearance(rating=6, episode=episode, guest=guest)
        db.session.add(appearance)
        db.session.commit()

def test_multiple_appearances_same_guest_episode(app):
    episode = Episode(date="1/7/2023", number=7)
    guest = Guest(name="Multi Appearance", occupation="Tester")
    db.session.add_all([episode, guest])
    db.session.commit()

    appearance1 = Appearance(rating=3, episode=episode, guest=guest)
    appearance2 = Appearance(rating=4, episode=episode, guest=guest)

    db.session.add(appearance1)
    db.session.add(appearance2)
    db.session.commit()

    appearances = Appearance.query.filter_by(episode_id=episode.id, guest_id=guest.id).all()
    assert len(appearances) == 2

def test_cascade_delete_all_appearances(app):
    episode = Episode(date="1/8/2023", number=8)
    guest1 = Guest(name="Guest One", occupation="Tester")
    guest2 = Guest(name="Guest Two", occupation="Tester")
    db.session.add_all([episode, guest1, guest2])
    db.session.commit()

    appearance1 = Appearance(rating=4, episode=episode, guest=guest1)
    appearance2 = Appearance(rating=5, episode=episode, guest=guest2)
    db.session.add_all([appearance1, appearance2])
    db.session.commit()

    appearance_ids = [appearance1.id, appearance2.id]

    db.session.delete(episode)
    db.session.commit()

    for id in appearance_ids:
        assert Appearance.query.get(id) is None

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_restful import Api, Resource
from sqlalchemy.exc import IntegrityError
from server.models import db, Episode, Guest, Appearance

app = Flask(__name__)

# Configure SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
migrate = Migrate(app, db)
api = Api(app)

@app.route('/')
def index():
    return jsonify({'message': 'Welcome to the Late Show API!'})

class EpisodesResource(Resource):
    def get(self):
        # GET /episodes
        episodes = Episode.query.all()
        # Return specific fields as per requirements
        result = [episode.to_dict(only=('id', 'date', 'number')) for episode in episodes]
        return result, 200

class EpisodeResource(Resource):
    def get(self, id):
        # GET /episodes/<int:id>
        episode = Episode.query.get(id)
        if not episode:
            return {'error': 'Episode not found'}, 404
        # Default to_dict() uses serialize_rules to include appearances (nested)
        return episode.to_dict(), 200

    def delete(self, id):
        # DELETE /episodes/<int:id>
        episode = Episode.query.get(id)
        if not episode:
            return {'error': 'Episode not found'}, 404
        db.session.delete(episode)
        db.session.commit()
        return '', 204

class GuestsResource(Resource):
    def get(self):
        # GET /guests
        guests = Guest.query.all()
        result = [guest.to_dict(only=('id', 'name', 'occupation')) for guest in guests]
        return result, 200

class AppearancesResource(Resource):
    def post(self):
        # POST /appearances
        data = request.get_json()
        
        # Extract data
        rating = data.get('rating')
        episode_id = data.get('episode_id')
        guest_id = data.get('guest_id')

        errors = []

        # 1. Validate Rating
        if rating is None:
            errors.append('Rating is required')
        elif not isinstance(rating, int):
            errors.append('Rating must be an integer')
        elif rating < 1 or rating > 5:
            errors.append('Rating must be between 1 and 5 inclusive')

        # 2. Validate Relationships (Episode)
        episode = None
        if episode_id is None:
            errors.append('episode_id is required')
        else:
            episode = Episode.query.get(episode_id)
            if not episode:
                errors.append('Episode not found')

        # 3. Validate Relationships (Guest)
        guest = None
        if guest_id is None:
            errors.append('guest_id is required')
        else:
            guest = Guest.query.get(guest_id)
            if not guest:
                errors.append('Guest not found')

        # If any errors accumulated, return 400
        if errors:
            return {'errors': errors}, 400

        # Create Appearance
        appearance = Appearance(rating=rating, episode_id=episode_id, guest_id=guest_id)
        
        try:
            db.session.add(appearance)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {'errors': ['Database integrity error']}, 400
        except ValueError as e:
            # Catch validation errors from the Model if they slip through
            return {'errors': [str(e)]}, 400

        # Construct Response with Nested Data
        # The prompt requires the appearance to return with full nested episode and guest objects.
        appearance_dict = appearance.to_dict()
        appearance_dict['episode'] = episode.to_dict(only=('id', 'date', 'number'))
        appearance_dict['guest'] = guest.to_dict(only=('id', 'name', 'occupation'))

        return appearance_dict, 201

# Register Resources
api.add_resource(EpisodesResource, '/episodes')
api.add_resource(EpisodeResource, '/episodes/<int:id>')
api.add_resource(GuestsResource, '/guests')
api.add_resource(AppearancesResource, '/appearances')

if __name__ == '__main__':
    app.run(port=5555, debug=True)
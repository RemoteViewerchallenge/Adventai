from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class StoryWorld(db.Model):
    __tablename__ = 'story_worlds'
    
    id = db.Column(db.Integer, primary_key=True)
    creator_id = db.Column(db.String(100), nullable=False, index=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    # World attributes
    genre = db.Column(db.String(50), nullable=False)
    setting = db.Column(db.String(100))  # medieval, modern, futuristic, fantasy, etc.
    world_rules = db.Column(db.Text)  # JSON object describing world physics, magic, etc.
    
    # Visual and audio style
    visual_style = db.Column(db.String(50))
    audio_style = db.Column(db.String(50))
    
    # World state
    current_events = db.Column(db.Text)  # JSON array of ongoing world events
    world_history = db.Column(db.Text)  # JSON array of historical events
    
    # Sharing and collaboration
    is_public = db.Column(db.Boolean, default=False)
    collaboration_mode = db.Column(db.String(50), default='private')  # private, invite_only, public
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    stories = db.relationship('Story', backref='world', lazy=True)
    locations = db.relationship('WorldLocation', backref='world', lazy=True)
    
    def get_world_rules(self):
        if self.world_rules:
            return json.loads(self.world_rules)
        return {}
    
    def set_world_rules(self, rules):
        self.world_rules = json.dumps(rules)
    
    def get_current_events(self):
        if self.current_events:
            return json.loads(self.current_events)
        return []
    
    def add_world_event(self, event):
        events = self.get_current_events()
        event['timestamp'] = datetime.utcnow().isoformat()
        events.append(event)
        self.current_events = json.dumps(events)
    
    def to_dict(self):
        return {
            'id': self.id,
            'creator_id': self.creator_id,
            'name': self.name,
            'description': self.description,
            'genre': self.genre,
            'setting': self.setting,
            'world_rules': self.get_world_rules(),
            'visual_style': self.visual_style,
            'audio_style': self.audio_style,
            'current_events': self.get_current_events(),
            'is_public': self.is_public,
            'collaboration_mode': self.collaboration_mode,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class WorldLocation(db.Model):
    __tablename__ = 'world_locations'
    
    id = db.Column(db.Integer, primary_key=True)
    world_id = db.Column(db.Integer, db.ForeignKey('story_worlds.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    # Location attributes
    location_type = db.Column(db.String(50))  # city, forest, dungeon, etc.
    visual_description = db.Column(db.Text)
    atmosphere = db.Column(db.String(100))
    
    # Location state
    current_state = db.Column(db.Text)  # JSON object describing current location state
    available_actions = db.Column(db.Text)  # JSON array of possible actions
    
    # Connections to other locations
    connected_locations = db.Column(db.Text)  # JSON array of location IDs
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_current_state(self):
        if self.current_state:
            return json.loads(self.current_state)
        return {}
    
    def get_available_actions(self):
        if self.available_actions:
            return json.loads(self.available_actions)
        return []
    
    def get_connected_locations(self):
        if self.connected_locations:
            return json.loads(self.connected_locations)
        return []
    
    def to_dict(self):
        return {
            'id': self.id,
            'world_id': self.world_id,
            'name': self.name,
            'description': self.description,
            'location_type': self.location_type,
            'visual_description': self.visual_description,
            'atmosphere': self.atmosphere,
            'current_state': self.get_current_state(),
            'available_actions': self.get_available_actions(),
            'connected_locations': self.get_connected_locations(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Story(db.Model):
    __tablename__ = 'stories'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False, index=True)
    character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    world_id = db.Column(db.Integer, db.ForeignKey('story_worlds.id'), nullable=True)
    
    # Story attributes
    title = db.Column(db.String(200), nullable=False)
    genre = db.Column(db.String(50))
    story_type = db.Column(db.String(50), default='adventure')  # adventure, romance, mystery, etc.
    
    # Story state
    current_segment = db.Column(db.Integer, default=1)
    current_location_id = db.Column(db.Integer, db.ForeignKey('world_locations.id'), nullable=True)
    story_context = db.Column(db.Text)  # JSON array of context information
    story_memory = db.Column(db.Text)  # JSON object for long-term story memory
    
    # Branching and collaboration
    parent_story_id = db.Column(db.Integer, db.ForeignKey('stories.id'), nullable=True)
    branch_point = db.Column(db.Integer, nullable=True)  # Segment number where branch occurred
    is_collaborative = db.Column(db.Boolean, default=False)
    collaboration_settings = db.Column(db.Text)  # JSON object with collaboration rules
    
    # Content generation settings
    content_preferences = db.Column(db.Text)  # JSON object with user preferences
    generation_settings = db.Column(db.Text)  # JSON object with AI generation parameters
    
    # Story status and sharing
    status = db.Column(db.String(20), default='active')  # active, paused, completed, archived
    is_public = db.Column(db.Boolean, default=False)
    sharing_settings = db.Column(db.Text)  # JSON object with sharing preferences
    
    # Analytics and metrics
    total_segments = db.Column(db.Integer, default=0)
    total_words = db.Column(db.Integer, default=0)
    engagement_score = db.Column(db.Float, default=0.0)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_activity = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    segments = db.relationship('StorySegment', backref='story', lazy=True, order_by='StorySegment.segment_number')
    collaborators = db.relationship('StoryCollaborator', backref='story', lazy=True)
    branches = db.relationship('Story', backref=db.backref('parent_story', remote_side=[id]), lazy=True)
    current_location = db.relationship('WorldLocation', foreign_keys=[current_location_id])
    
    def get_story_context(self):
        if self.story_context:
            return json.loads(self.story_context)
        return []
    
    def add_context(self, context_item):
        context = self.get_story_context()
        context.append(context_item)
        # Keep only last 20 context items to manage memory
        if len(context) > 20:
            context = context[-20:]
        self.story_context = json.dumps(context)
    
    def get_story_memory(self):
        if self.story_memory:
            return json.loads(self.story_memory)
        return {}
    
    def update_memory(self, key, value):
        memory = self.get_story_memory()
        memory[key] = value
        self.story_memory = json.dumps(memory)
    
    def get_content_preferences(self):
        if self.content_preferences:
            return json.loads(self.content_preferences)
        return {}
    
    def get_generation_settings(self):
        if self.generation_settings:
            return json.loads(self.generation_settings)
        return {}
    
    def to_dict(self, include_segments=False):
        result = {
            'id': self.id,
            'user_id': self.user_id,
            'character_id': self.character_id,
            'world_id': self.world_id,
            'title': self.title,
            'genre': self.genre,
            'story_type': self.story_type,
            'current_segment': self.current_segment,
            'current_location_id': self.current_location_id,
            'story_context': self.get_story_context(),
            'story_memory': self.get_story_memory(),
            'parent_story_id': self.parent_story_id,
            'branch_point': self.branch_point,
            'is_collaborative': self.is_collaborative,
            'collaboration_settings': json.loads(self.collaboration_settings) if self.collaboration_settings else {},
            'content_preferences': self.get_content_preferences(),
            'generation_settings': self.get_generation_settings(),
            'status': self.status,
            'is_public': self.is_public,
            'sharing_settings': json.loads(self.sharing_settings) if self.sharing_settings else {},
            'total_segments': self.total_segments,
            'total_words': self.total_words,
            'engagement_score': self.engagement_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_activity': self.last_activity.isoformat() if self.last_activity else None
        }
        
        if include_segments:
            result['segments'] = [segment.to_dict() for segment in self.segments]
        
        return result


class StorySegment(db.Model):
    __tablename__ = 'story_segments'
    
    id = db.Column(db.Integer, primary_key=True)
    story_id = db.Column(db.Integer, db.ForeignKey('stories.id'), nullable=False)
    segment_number = db.Column(db.Integer, nullable=False)
    
    # Content
    narrative_text = db.Column(db.Text, nullable=False)
    user_input = db.Column(db.Text)
    
    # Generated media
    image_url = db.Column(db.String(500))
    image_prompt = db.Column(db.Text)
    audio_url = db.Column(db.String(500))
    audio_transcript = db.Column(db.Text)
    
    # Content metadata
    content_type = db.Column(db.String(50), default='narrative')  # narrative, dialogue, action, description
    emotional_tone = db.Column(db.String(50))
    narrative_importance = db.Column(db.Float, default=0.5)  # 0.0 to 1.0
    
    # Generation metadata
    generation_time = db.Column(db.Float)  # Time taken to generate content
    generation_model = db.Column(db.String(100))
    generation_parameters = db.Column(db.Text)  # JSON object with generation settings
    
    # User interaction
    user_rating = db.Column(db.Integer)  # 1-5 rating
    user_feedback = db.Column(db.Text)
    regeneration_count = db.Column(db.Integer, default=0)
    
    # Branching support
    choice_options = db.Column(db.Text)  # JSON array of choice options presented to user
    selected_choice = db.Column(db.Text)  # User's selected choice
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_choice_options(self):
        if self.choice_options:
            return json.loads(self.choice_options)
        return []
    
    def get_generation_parameters(self):
        if self.generation_parameters:
            return json.loads(self.generation_parameters)
        return {}
    
    def to_dict(self):
        return {
            'id': self.id,
            'story_id': self.story_id,
            'segment_number': self.segment_number,
            'narrative_text': self.narrative_text,
            'user_input': self.user_input,
            'image_url': self.image_url,
            'image_prompt': self.image_prompt,
            'audio_url': self.audio_url,
            'audio_transcript': self.audio_transcript,
            'content_type': self.content_type,
            'emotional_tone': self.emotional_tone,
            'narrative_importance': self.narrative_importance,
            'generation_time': self.generation_time,
            'generation_model': self.generation_model,
            'generation_parameters': self.get_generation_parameters(),
            'user_rating': self.user_rating,
            'user_feedback': self.user_feedback,
            'regeneration_count': self.regeneration_count,
            'choice_options': self.get_choice_options(),
            'selected_choice': self.selected_choice,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class StoryCollaborator(db.Model):
    __tablename__ = 'story_collaborators'
    
    id = db.Column(db.Integer, primary_key=True)
    story_id = db.Column(db.Integer, db.ForeignKey('stories.id'), nullable=False)
    user_id = db.Column(db.String(100), nullable=False)
    character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=True)
    
    # Collaboration role and permissions
    role = db.Column(db.String(50), default='participant')  # creator, co-author, participant, observer
    permissions = db.Column(db.Text)  # JSON object with specific permissions
    
    # Collaboration status
    status = db.Column(db.String(20), default='active')  # active, inactive, removed
    last_contribution = db.Column(db.DateTime)
    contribution_count = db.Column(db.Integer, default=0)
    
    # Metadata
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    character = db.relationship('Character', foreign_keys=[character_id])
    
    def get_permissions(self):
        if self.permissions:
            return json.loads(self.permissions)
        return {}
    
    def to_dict(self):
        return {
            'id': self.id,
            'story_id': self.story_id,
            'user_id': self.user_id,
            'character_id': self.character_id,
            'character': self.character.to_dict() if self.character else None,
            'role': self.role,
            'permissions': self.get_permissions(),
            'status': self.status,
            'last_contribution': self.last_contribution.isoformat() if self.last_contribution else None,
            'contribution_count': self.contribution_count,
            'joined_at': self.joined_at.isoformat() if self.joined_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


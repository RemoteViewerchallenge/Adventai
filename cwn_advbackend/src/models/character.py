from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Character(db.Model):
    __tablename__ = 'characters'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    
    # Basic character attributes
    perspective = db.Column(db.String(20), nullable=False)  # 1st_person, 3rd_person
    gender = db.Column(db.String(20), nullable=False)
    age = db.Column(db.Integer, default=25)
    career = db.Column(db.String(100), nullable=False)
    
    # Visual attributes
    image_style = db.Column(db.String(50), nullable=False)  # anime, fantasy, realistic
    avatar_url = db.Column(db.String(500))
    visual_description = db.Column(db.Text)
    
    # Personality and traits (stored as JSON)
    personality_traits = db.Column(db.Text)  # JSON array
    background_story = db.Column(db.Text)
    goals = db.Column(db.Text)  # JSON array
    fears = db.Column(db.Text)  # JSON array
    
    # Voice attributes
    voice_id = db.Column(db.String(100))
    voice_style = db.Column(db.String(50))
    
    # Character development tracking
    experience_points = db.Column(db.Integer, default=0)
    skills = db.Column(db.Text)  # JSON object
    character_arc = db.Column(db.Text)  # JSON array of development milestones
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    stories = db.relationship('Story', backref='main_character', lazy=True, foreign_keys='Story.character_id')
    relationships = db.relationship('CharacterRelationship', 
                                  foreign_keys='CharacterRelationship.character_id',
                                  backref='character', lazy=True)
    
    def __init__(self, user_id, name, perspective, gender, career, image_style, **kwargs):
        self.user_id = user_id
        self.name = name
        self.perspective = perspective
        self.gender = gender
        self.career = career
        self.image_style = image_style
        
        # Set optional attributes
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def get_personality_traits(self):
        """Get personality traits as a list"""
        if self.personality_traits:
            return json.loads(self.personality_traits)
        return []
    
    def set_personality_traits(self, traits):
        """Set personality traits from a list"""
        self.personality_traits = json.dumps(traits)
    
    def get_goals(self):
        """Get goals as a list"""
        if self.goals:
            return json.loads(self.goals)
        return []
    
    def set_goals(self, goals):
        """Set goals from a list"""
        self.goals = json.dumps(goals)
    
    def get_fears(self):
        """Get fears as a list"""
        if self.fears:
            return json.loads(self.fears)
        return []
    
    def set_fears(self, fears):
        """Set fears from a list"""
        self.fears = json.dumps(fears)
    
    def get_skills(self):
        """Get skills as a dictionary"""
        if self.skills:
            return json.loads(self.skills)
        return {}
    
    def set_skills(self, skills):
        """Set skills from a dictionary"""
        self.skills = json.dumps(skills)
    
    def get_character_arc(self):
        """Get character arc as a list of milestones"""
        if self.character_arc:
            return json.loads(self.character_arc)
        return []
    
    def add_character_milestone(self, milestone):
        """Add a milestone to character development arc"""
        arc = self.get_character_arc()
        milestone['timestamp'] = datetime.utcnow().isoformat()
        arc.append(milestone)
        self.character_arc = json.dumps(arc)
    
    def to_dict(self):
        """Convert character to dictionary for API responses"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'perspective': self.perspective,
            'gender': self.gender,
            'age': self.age,
            'career': self.career,
            'image_style': self.image_style,
            'avatar_url': self.avatar_url,
            'visual_description': self.visual_description,
            'personality_traits': self.get_personality_traits(),
            'background_story': self.background_story,
            'goals': self.get_goals(),
            'fears': self.get_fears(),
            'voice_id': self.voice_id,
            'voice_style': self.voice_style,
            'experience_points': self.experience_points,
            'skills': self.get_skills(),
            'character_arc': self.get_character_arc(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class CharacterRelationship(db.Model):
    __tablename__ = 'character_relationships'
    
    id = db.Column(db.Integer, primary_key=True)
    character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    related_character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    
    # Relationship attributes
    relationship_type = db.Column(db.String(50), nullable=False)  # family, friend, romantic, rival, etc.
    relationship_strength = db.Column(db.Float, default=0.5)  # -1.0 to 1.0
    relationship_history = db.Column(db.Text)  # JSON array of relationship events
    current_status = db.Column(db.String(100))
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    related_character = db.relationship('Character', foreign_keys=[related_character_id])
    
    def get_relationship_history(self):
        """Get relationship history as a list"""
        if self.relationship_history:
            return json.loads(self.relationship_history)
        return []
    
    def add_relationship_event(self, event):
        """Add an event to relationship history"""
        history = self.get_relationship_history()
        event['timestamp'] = datetime.utcnow().isoformat()
        history.append(event)
        self.relationship_history = json.dumps(history)
    
    def to_dict(self):
        """Convert relationship to dictionary for API responses"""
        return {
            'id': self.id,
            'character_id': self.character_id,
            'related_character_id': self.related_character_id,
            'related_character': self.related_character.to_dict() if self.related_character else None,
            'relationship_type': self.relationship_type,
            'relationship_strength': self.relationship_strength,
            'relationship_history': self.get_relationship_history(),
            'current_status': self.current_status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


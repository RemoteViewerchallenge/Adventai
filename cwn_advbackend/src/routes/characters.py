from flask import Blueprint, request, jsonify
from src.models.character import db, Character, CharacterRelationship
from src.services.ai_services import AIServiceManager, AIServiceError
import os
import base64
import uuid
from datetime import datetime

characters_bp = Blueprint('characters', __name__)

# Initialize AI services
ai_manager = AIServiceManager(
    huggingface_key=os.getenv('HUGGINGFACE_API_KEY', ''),
    elevenlabs_key=os.getenv('ELEVENLABS_API_KEY', '')
)

@characters_bp.route('/characters', methods=['POST'])
def create_character():
    """Create a new character with AI-generated avatar and traits"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['user_id', 'perspective', 'gender', 'career', 'image_style']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Generate character name if not provided
        name = data.get('name')
        if not name:
            name = f"{data['gender'].title()} {data['career'].replace('_', ' ').title()}"
        
        # Create character instance
        character = Character(
            user_id=data['user_id'],
            name=name,
            perspective=data['perspective'],
            gender=data['gender'],
            career=data['career'],
            image_style=data['image_style'],
            age=data.get('age', 25)
        )
        
        # Generate personality traits based on career and gender
        personality_traits = generate_personality_traits(data['career'], data['gender'])
        character.set_personality_traits(personality_traits)
        
        # Generate background story
        background = generate_background_story(data['career'], data['gender'], personality_traits)
        character.background_story = background
        
        # Generate goals and fears
        goals = generate_character_goals(data['career'], personality_traits)
        character.set_goals(goals)
        
        fears = generate_character_fears(personality_traits)
        character.set_fears(fears)
        
        # Generate visual description
        visual_desc = generate_visual_description(data['gender'], data['career'], data.get('age', 25))
        character.visual_description = visual_desc
        
        # Save character to database first to get ID
        db.session.add(character)
        db.session.commit()
        
        # Generate avatar image
        try:
            character_context = {
                'name': character.name,
                'gender': character.gender,
                'age': character.age,
                'career': character.career,
                'visual_description': character.visual_description
            }
            
            image_result = ai_manager.stable_diffusion.generate_character_image(
                character_context, style=data['image_style']
            )
            
            # Save avatar image
            avatar_filename = f"avatar_{character.id}_{uuid.uuid4().hex[:8]}.png"
            avatar_path = os.path.join('src', 'static', 'avatars', avatar_filename)
            
            # Ensure avatars directory exists
            os.makedirs(os.path.dirname(avatar_path), exist_ok=True)
            
            # Decode and save image
            image_data = base64.b64decode(image_result['image_data'])
            with open(avatar_path, 'wb') as f:
                f.write(image_data)
            
            character.avatar_url = f"/static/avatars/{avatar_filename}"
            
        except Exception as e:
            print(f"Avatar generation failed: {str(e)}")
            character.avatar_url = "/static/avatars/default_avatar.png"
        
        # Update character with avatar URL
        db.session.commit()
        
        return jsonify(character.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@characters_bp.route('/characters/<int:character_id>', methods=['GET'])
def get_character(character_id):
    """Get character by ID"""
    try:
        character = Character.query.get(character_id)
        if not character:
            return jsonify({'error': 'Character not found'}), 404
        
        return jsonify(character.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@characters_bp.route('/characters/<int:character_id>', methods=['PUT'])
def update_character(character_id):
    """Update character information"""
    try:
        character = Character.query.get(character_id)
        if not character:
            return jsonify({'error': 'Character not found'}), 404
        
        data = request.get_json()
        
        # Update allowed fields
        updatable_fields = ['name', 'age', 'background_story', 'visual_description']
        for field in updatable_fields:
            if field in data:
                setattr(character, field, data[field])
        
        # Update JSON fields
        if 'personality_traits' in data:
            character.set_personality_traits(data['personality_traits'])
        
        if 'goals' in data:
            character.set_goals(data['goals'])
        
        if 'fears' in data:
            character.set_fears(data['fears'])
        
        if 'skills' in data:
            character.set_skills(data['skills'])
        
        character.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify(character.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@characters_bp.route('/characters/<int:character_id>/development', methods=['POST'])
def add_character_development(character_id):
    """Add character development milestone"""
    try:
        character = Character.query.get(character_id)
        if not character:
            return jsonify({'error': 'Character not found'}), 404
        
        data = request.get_json()
        milestone = {
            'type': data.get('type', 'experience'),
            'description': data.get('description', ''),
            'impact': data.get('impact', {}),
            'story_context': data.get('story_context', '')
        }
        
        character.add_character_milestone(milestone)
        
        # Update experience points
        character.experience_points += data.get('experience_points', 10)
        
        # Update skills if provided
        if 'skill_changes' in data:
            skills = character.get_skills()
            for skill, change in data['skill_changes'].items():
                skills[skill] = skills.get(skill, 0) + change
            character.set_skills(skills)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Character development added',
            'character': character.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@characters_bp.route('/characters/<int:character_id>/relationships', methods=['POST'])
def create_relationship(character_id):
    """Create relationship between characters"""
    try:
        character = Character.query.get(character_id)
        if not character:
            return jsonify({'error': 'Character not found'}), 404
        
        data = request.get_json()
        
        # Validate required fields
        if 'related_character_id' not in data or 'relationship_type' not in data:
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Check if related character exists
        related_character = Character.query.get(data['related_character_id'])
        if not related_character:
            return jsonify({'error': 'Related character not found'}), 404
        
        # Create relationship
        relationship = CharacterRelationship(
            character_id=character_id,
            related_character_id=data['related_character_id'],
            relationship_type=data['relationship_type'],
            relationship_strength=data.get('relationship_strength', 0.5),
            current_status=data.get('current_status', 'neutral')
        )
        
        if 'relationship_history' in data:
            relationship.relationship_history = data['relationship_history']
        
        db.session.add(relationship)
        db.session.commit()
        
        return jsonify(relationship.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@characters_bp.route('/characters/<int:character_id>/relationships', methods=['GET'])
def get_character_relationships(character_id):
    """Get all relationships for a character"""
    try:
        character = Character.query.get(character_id)
        if not character:
            return jsonify({'error': 'Character not found'}), 404
        
        relationships = CharacterRelationship.query.filter_by(character_id=character_id).all()
        
        return jsonify([rel.to_dict() for rel in relationships]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@characters_bp.route('/characters/user/<user_id>', methods=['GET'])
def get_user_characters(user_id):
    """Get all characters for a user"""
    try:
        characters = Character.query.filter_by(user_id=user_id).all()
        return jsonify([char.to_dict() for char in characters]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@characters_bp.route('/characters/<int:character_id>/regenerate-avatar', methods=['POST'])
def regenerate_avatar(character_id):
    """Regenerate character avatar"""
    try:
        character = Character.query.get(character_id)
        if not character:
            return jsonify({'error': 'Character not found'}), 404
        
        data = request.get_json()
        style = data.get('style', character.image_style)
        scene_description = data.get('scene_description', '')
        
        character_context = {
            'name': character.name,
            'gender': character.gender,
            'age': character.age,
            'career': character.career,
            'visual_description': character.visual_description
        }
        
        image_result = ai_manager.stable_diffusion.generate_character_image(
            character_context, scene_description, style=style
        )
        
        # Save new avatar image
        avatar_filename = f"avatar_{character.id}_{uuid.uuid4().hex[:8]}.png"
        avatar_path = os.path.join('src', 'static', 'avatars', avatar_filename)
        
        # Decode and save image
        image_data = base64.b64decode(image_result['image_data'])
        with open(avatar_path, 'wb') as f:
            f.write(image_data)
        
        character.avatar_url = f"/static/avatars/{avatar_filename}"
        character.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Avatar regenerated successfully',
            'avatar_url': character.avatar_url,
            'generation_time': image_result.get('generation_time', 0)
        }), 200
        
    except AIServiceError as e:
        return jsonify({'error': f'AI service error: {str(e)}'}), 503
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Helper functions for character generation
def generate_personality_traits(career, gender):
    """Generate personality traits based on career and gender"""
    career_traits = {
        'ceo': ['ambitious', 'decisive', 'strategic', 'confident'],
        'hip_hop_artist': ['creative', 'expressive', 'passionate', 'rebellious'],
        'unemployed': ['resourceful', 'adaptable', 'determined', 'hopeful'],
        'scientist': ['analytical', 'curious', 'methodical', 'innovative'],
        'teacher': ['patient', 'nurturing', 'knowledgeable', 'inspiring'],
        'artist': ['creative', 'sensitive', 'intuitive', 'expressive']
    }
    
    base_traits = career_traits.get(career, ['adaptable', 'curious', 'determined', 'friendly'])
    
    # Add some randomization
    additional_traits = ['loyal', 'brave', 'witty', 'compassionate', 'independent', 'optimistic']
    import random
    base_traits.extend(random.sample(additional_traits, 2))
    
    return base_traits

def generate_background_story(career, gender, personality_traits):
    """Generate background story based on character attributes"""
    templates = {
        'ceo': f"A successful {gender} executive with years of corporate experience. Known for being {', '.join(personality_traits[:2])}, they have built their career through strategic thinking and decisive leadership.",
        'hip_hop_artist': f"An emerging {gender} artist from the streets, using music to express their truth. Their {', '.join(personality_traits[:2])} nature drives their artistic vision and connects them with their audience.",
        'unemployed': f"A {gender} currently between opportunities, but far from defeated. Their {', '.join(personality_traits[:2])} spirit keeps them moving forward despite current challenges."
    }
    
    return templates.get(career, f"A {gender} with a unique background, characterized by being {', '.join(personality_traits[:3])}.")

def generate_character_goals(career, personality_traits):
    """Generate character goals based on career and personality"""
    career_goals = {
        'ceo': ['expand business empire', 'maintain work-life balance', 'mentor others'],
        'hip_hop_artist': ['achieve musical recognition', 'inspire others through art', 'stay true to roots'],
        'unemployed': ['find meaningful work', 'achieve financial stability', 'discover true purpose']
    }
    
    return career_goals.get(career, ['achieve personal growth', 'help others', 'find happiness'])

def generate_character_fears(personality_traits):
    """Generate character fears based on personality traits"""
    fear_map = {
        'ambitious': 'failure to achieve goals',
        'creative': 'losing artistic inspiration',
        'confident': 'being proven wrong publicly',
        'sensitive': 'emotional rejection',
        'brave': 'letting others down',
        'loyal': 'betrayal by trusted friends'
    }
    
    fears = []
    for trait in personality_traits[:3]:
        if trait in fear_map:
            fears.append(fear_map[trait])
    
    # Add common fears
    fears.extend(['being alone', 'losing loved ones'])
    
    return fears[:4]  # Limit to 4 fears

def generate_visual_description(gender, career, age):
    """Generate visual description for character"""
    age_desc = "young" if age < 25 else "middle-aged" if age < 45 else "mature"
    
    career_style = {
        'ceo': 'professional attire, confident posture',
        'hip_hop_artist': 'urban fashion, expressive style',
        'unemployed': 'casual clothing, determined expression'
    }
    
    style = career_style.get(career, 'casual attire, friendly demeanor')
    
    return f"A {age_desc} {gender} with {style}, distinctive features that reflect their personality and background."


from flask import Blueprint, request, jsonify
from src.models.character import Character
from src.models.story import db, Story, StorySegment, StoryWorld, StoryCollaborator
from src.services.ai_services import AIServiceManager, AIServiceError
import os
import base64
import uuid
from datetime import datetime

stories_bp = Blueprint('stories', __name__)

# Initialize AI services
ai_manager = AIServiceManager(
    huggingface_key=os.getenv('HUGGINGFACE_API_KEY', ''),
    elevenlabs_key=os.getenv('ELEVENLABS_API_KEY', '')
)

@stories_bp.route('/stories', methods=['POST'])
def create_story():
    """Create a new story with initial AI-generated content"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['user_id', 'character_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Get character
        character = Character.query.get(data['character_id'])
        if not character:
            return jsonify({'error': 'Character not found'}), 404
        
        # Create story
        story = Story(
            user_id=data['user_id'],
            character_id=data['character_id'],
            world_id=data.get('world_id'),
            title=data.get('title', f"{character.name}'s Adventure"),
            genre=data.get('genre', 'adventure'),
            story_type=data.get('story_type', 'adventure')
        )
        
        # Set content preferences
        content_prefs = {
            'generate_images': data.get('generate_images', True),
            'generate_audio': data.get('generate_audio', True),
            'image_style': character.image_style,
            'narrative_style': data.get('narrative_style', 'descriptive'),
            'content_rating': data.get('content_rating', 'pg13')
        }
        story.content_preferences = str(content_prefs).replace("'", '"')
        
        # Set generation settings
        gen_settings = {
            'max_length': data.get('max_length', 500),
            'temperature': data.get('temperature', 0.8),
            'creativity_level': data.get('creativity_level', 'medium')
        }
        story.generation_settings = str(gen_settings).replace("'", '"')
        
        # Save story to get ID
        db.session.add(story)
        db.session.commit()
        
        # Generate initial story segment
        initial_prompt = data.get('initial_prompt', 'Begin an exciting adventure story.')
        
        character_context = {
            'name': character.name,
            'perspective': character.perspective,
            'gender': character.gender,
            'age': character.age,
            'career': character.career,
            'personality_traits': character.get_personality_traits(),
            'background_story': character.background_story,
            'goals': character.get_goals(),
            'fears': character.get_fears(),
            'image_style': character.image_style
        }
        
        # Generate initial segment
        segment_result = ai_manager.generate_story_segment(
            initial_prompt,
            character_context,
            [],  # No story context for first segment
            content_prefs
        )
        
        # Create initial story segment
        initial_segment = StorySegment(
            story_id=story.id,
            segment_number=1,
            narrative_text=segment_result['narrative']['text'],
            user_input=initial_prompt,
            content_type='narrative',
            generation_time=segment_result.get('generation_time', 0),
            generation_model=segment_result['narrative'].get('model', 'Mixtral-8x7B'),
            generation_parameters=str(segment_result['narrative'].get('parameters', {})).replace("'", '"')
        )
        
        # Save generated media
        if segment_result.get('image'):
            image_filename = f"story_{story.id}_segment_1_{uuid.uuid4().hex[:8]}.png"
            image_path = os.path.join('src', 'static', 'story_images', image_filename)
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(image_path), exist_ok=True)
            
            # Save image
            image_data = base64.b64decode(segment_result['image']['image_data'])
            with open(image_path, 'wb') as f:
                f.write(image_data)
            
            initial_segment.image_url = f"/static/story_images/{image_filename}"
            initial_segment.image_prompt = segment_result['image'].get('prompt', '')
        
        if segment_result.get('audio'):
            audio_filename = f"story_{story.id}_segment_1_{uuid.uuid4().hex[:8]}.mp3"
            audio_path = os.path.join('src', 'static', 'story_audio', audio_filename)
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(audio_path), exist_ok=True)
            
            # Save audio
            audio_data = base64.b64decode(segment_result['audio']['audio_data'])
            with open(audio_path, 'wb') as f:
                f.write(audio_data)
            
            initial_segment.audio_url = f"/static/story_audio/{audio_filename}"
            initial_segment.audio_transcript = segment_result['audio'].get('text', '')
        
        # Save segment
        db.session.add(initial_segment)
        
        # Update story with initial context
        story.add_context(f"Story begins: {segment_result['narrative']['text'][:100]}...")
        story.total_segments = 1
        story.total_words = len(segment_result['narrative']['text'].split())
        story.last_activity = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'story': story.to_dict(),
            'initial_segment': initial_segment.to_dict()
        }), 201
        
    except AIServiceError as e:
        db.session.rollback()
        return jsonify({'error': f'AI service error: {str(e)}'}), 503
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@stories_bp.route('/stories/<int:story_id>/continue', methods=['POST'])
def continue_story(story_id):
    """Continue a story with user input"""
    try:
        story = Story.query.get(story_id)
        if not story:
            return jsonify({'error': 'Story not found'}), 404
        
        data = request.get_json()
        user_input = data.get('user_input', '')
        
        if not user_input:
            return jsonify({'error': 'User input is required'}), 400
        
        # Get character context
        character = Character.query.get(story.character_id)
        character_context = {
            'name': character.name,
            'perspective': character.perspective,
            'gender': character.gender,
            'age': character.age,
            'career': character.career,
            'personality_traits': character.get_personality_traits(),
            'background_story': character.background_story,
            'goals': character.get_goals(),
            'fears': character.get_fears(),
            'image_style': character.image_style
        }
        
        # Get story context
        story_context = story.get_story_context()
        
        # Get content preferences
        content_prefs = story.get_content_preferences()
        
        # Generate next segment
        segment_result = ai_manager.generate_story_segment(
            user_input,
            character_context,
            story_context,
            content_prefs
        )
        
        # Create new story segment
        next_segment_number = story.current_segment + 1
        new_segment = StorySegment(
            story_id=story.id,
            segment_number=next_segment_number,
            narrative_text=segment_result['narrative']['text'],
            user_input=user_input,
            content_type='narrative',
            generation_time=segment_result.get('generation_time', 0),
            generation_model=segment_result['narrative'].get('model', 'Mixtral-8x7B'),
            generation_parameters=str(segment_result['narrative'].get('parameters', {})).replace("'", '"')
        )
        
        # Save generated media
        if segment_result.get('image'):
            image_filename = f"story_{story.id}_segment_{next_segment_number}_{uuid.uuid4().hex[:8]}.png"
            image_path = os.path.join('src', 'static', 'story_images', image_filename)
            
            os.makedirs(os.path.dirname(image_path), exist_ok=True)
            
            image_data = base64.b64decode(segment_result['image']['image_data'])
            with open(image_path, 'wb') as f:
                f.write(image_data)
            
            new_segment.image_url = f"/static/story_images/{image_filename}"
            new_segment.image_prompt = segment_result['image'].get('prompt', '')
        
        if segment_result.get('audio'):
            audio_filename = f"story_{story.id}_segment_{next_segment_number}_{uuid.uuid4().hex[:8]}.mp3"
            audio_path = os.path.join('src', 'static', 'story_audio', audio_filename)
            
            os.makedirs(os.path.dirname(audio_path), exist_ok=True)
            
            audio_data = base64.b64decode(segment_result['audio']['audio_data'])
            with open(audio_path, 'wb') as f:
                f.write(audio_data)
            
            new_segment.audio_url = f"/static/story_audio/{audio_filename}"
            new_segment.audio_transcript = segment_result['audio'].get('text', '')
        
        # Save segment
        db.session.add(new_segment)
        
        # Update story
        story.current_segment = next_segment_number
        story.add_context(f"User: {user_input}")
        story.add_context(f"Story: {segment_result['narrative']['text'][:100]}...")
        story.total_segments += 1
        story.total_words += len(segment_result['narrative']['text'].split())
        story.last_activity = datetime.utcnow()
        
        # Update story memory with important events
        if 'important_event' in data:
            story.update_memory('last_important_event', data['important_event'])
        
        db.session.commit()
        
        return jsonify(new_segment.to_dict()), 201
        
    except AIServiceError as e:
        db.session.rollback()
        return jsonify({'error': f'AI service error: {str(e)}'}), 503
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@stories_bp.route('/stories/<int:story_id>', methods=['GET'])
def get_story(story_id):
    """Get complete story with all segments"""
    try:
        story = Story.query.get(story_id)
        if not story:
            return jsonify({'error': 'Story not found'}), 404
        
        return jsonify(story.to_dict(include_segments=True)), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@stories_bp.route('/stories/<int:story_id>/branch', methods=['POST'])
def create_story_branch(story_id):
    """Create a branch from an existing story"""
    try:
        parent_story = Story.query.get(story_id)
        if not parent_story:
            return jsonify({'error': 'Parent story not found'}), 404
        
        data = request.get_json()
        branch_point = data.get('branch_point', parent_story.current_segment)
        
        # Create branched story
        branch_story = Story(
            user_id=data.get('user_id', parent_story.user_id),
            character_id=parent_story.character_id,
            world_id=parent_story.world_id,
            title=data.get('title', f"{parent_story.title} - Branch"),
            genre=parent_story.genre,
            story_type=parent_story.story_type,
            parent_story_id=story_id,
            branch_point=branch_point,
            content_preferences=parent_story.content_preferences,
            generation_settings=parent_story.generation_settings
        )
        
        db.session.add(branch_story)
        db.session.commit()
        
        # Copy segments up to branch point
        parent_segments = StorySegment.query.filter(
            StorySegment.story_id == story_id,
            StorySegment.segment_number <= branch_point
        ).all()
        
        for segment in parent_segments:
            new_segment = StorySegment(
                story_id=branch_story.id,
                segment_number=segment.segment_number,
                narrative_text=segment.narrative_text,
                user_input=segment.user_input,
                image_url=segment.image_url,
                audio_url=segment.audio_url,
                content_type=segment.content_type,
                emotional_tone=segment.emotional_tone
            )
            db.session.add(new_segment)
        
        # Copy story context and memory up to branch point
        branch_story.story_context = parent_story.story_context
        branch_story.story_memory = parent_story.story_memory
        branch_story.current_segment = branch_point
        branch_story.total_segments = branch_point
        
        db.session.commit()
        
        return jsonify(branch_story.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@stories_bp.route('/stories/<int:story_id>/collaborators', methods=['POST'])
def add_collaborator(story_id):
    """Add a collaborator to a story"""
    try:
        story = Story.query.get(story_id)
        if not story:
            return jsonify({'error': 'Story not found'}), 404
        
        data = request.get_json()
        
        # Validate required fields
        if 'user_id' not in data:
            return jsonify({'error': 'Missing required field: user_id'}), 400
        
        # Check if user is already a collaborator
        existing = StoryCollaborator.query.filter_by(
            story_id=story_id,
            user_id=data['user_id']
        ).first()
        
        if existing:
            return jsonify({'error': 'User is already a collaborator'}), 400
        
        # Create collaborator
        collaborator = StoryCollaborator(
            story_id=story_id,
            user_id=data['user_id'],
            character_id=data.get('character_id'),
            role=data.get('role', 'participant'),
            permissions=str(data.get('permissions', {})).replace("'", '"')
        )
        
        db.session.add(collaborator)
        
        # Mark story as collaborative
        story.is_collaborative = True
        
        db.session.commit()
        
        return jsonify(collaborator.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@stories_bp.route('/stories/<int:story_id>/collaborators', methods=['GET'])
def get_collaborators(story_id):
    """Get all collaborators for a story"""
    try:
        story = Story.query.get(story_id)
        if not story:
            return jsonify({'error': 'Story not found'}), 404
        
        collaborators = StoryCollaborator.query.filter_by(story_id=story_id).all()
        
        return jsonify([collab.to_dict() for collab in collaborators]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@stories_bp.route('/stories/user/<user_id>', methods=['GET'])
def get_user_stories(user_id):
    """Get all stories for a user"""
    try:
        stories = Story.query.filter_by(user_id=user_id).order_by(Story.last_activity.desc()).all()
        return jsonify([story.to_dict() for story in stories]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@stories_bp.route('/stories/<int:story_id>/segments/<int:segment_id>/regenerate', methods=['POST'])
def regenerate_segment_content(story_id, segment_id):
    """Regenerate specific content for a story segment"""
    try:
        story = Story.query.get(story_id)
        if not story:
            return jsonify({'error': 'Story not found'}), 404
        
        segment = StorySegment.query.filter_by(story_id=story_id, id=segment_id).first()
        if not segment:
            return jsonify({'error': 'Segment not found'}), 404
        
        data = request.get_json()
        content_type = data.get('content_type', 'narrative')
        
        # Get character context
        character = Character.query.get(story.character_id)
        character_context = {
            'name': character.name,
            'perspective': character.perspective,
            'gender': character.gender,
            'age': character.age,
            'career': character.career,
            'personality_traits': character.get_personality_traits(),
            'background_story': character.background_story,
            'image_style': character.image_style
        }
        
        if content_type == 'narrative':
            # Regenerate narrative text
            story_context = story.get_story_context()
            result = ai_manager.mixtral.generate_narrative(
                segment.user_input,
                character_context,
                story_context
            )
            
            segment.narrative_text = result['text']
            segment.regeneration_count += 1
            
        elif content_type == 'image':
            # Regenerate image
            style = data.get('style', character.image_style)
            result = ai_manager.stable_diffusion.generate_scene_image(
                segment.narrative_text[:200],
                character_context,
                style=style
            )
            
            # Save new image
            image_filename = f"story_{story_id}_segment_{segment.segment_number}_regen_{uuid.uuid4().hex[:8]}.png"
            image_path = os.path.join('src', 'static', 'story_images', image_filename)
            
            os.makedirs(os.path.dirname(image_path), exist_ok=True)
            
            image_data = base64.b64decode(result['image_data'])
            with open(image_path, 'wb') as f:
                f.write(image_data)
            
            segment.image_url = f"/static/story_images/{image_filename}"
            segment.regeneration_count += 1
            
        elif content_type == 'audio':
            # Regenerate audio
            emotion = data.get('emotion', 'neutral')
            result = ai_manager.elevenlabs.synthesize_speech(
                segment.narrative_text,
                character_context,
                emotion=emotion
            )
            
            # Save new audio
            audio_filename = f"story_{story_id}_segment_{segment.segment_number}_regen_{uuid.uuid4().hex[:8]}.mp3"
            audio_path = os.path.join('src', 'static', 'story_audio', audio_filename)
            
            os.makedirs(os.path.dirname(audio_path), exist_ok=True)
            
            audio_data = base64.b64decode(result['audio_data'])
            with open(audio_path, 'wb') as f:
                f.write(audio_data)
            
            segment.audio_url = f"/static/story_audio/{audio_filename}"
            segment.regeneration_count += 1
        
        else:
            return jsonify({'error': f'Unknown content type: {content_type}'}), 400
        
        db.session.commit()
        
        return jsonify({
            'message': f'{content_type.title()} regenerated successfully',
            'segment': segment.to_dict()
        }), 200
        
    except AIServiceError as e:
        db.session.rollback()
        return jsonify({'error': f'AI service error: {str(e)}'}), 503
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@stories_bp.route('/stories/<int:story_id>/rate', methods=['POST'])
def rate_story_segment(story_id):
    """Rate a story segment"""
    try:
        data = request.get_json()
        segment_id = data.get('segment_id')
        rating = data.get('rating')
        feedback = data.get('feedback', '')
        
        if not segment_id or not rating:
            return jsonify({'error': 'Missing segment_id or rating'}), 400
        
        if rating < 1 or rating > 5:
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400
        
        segment = StorySegment.query.filter_by(story_id=story_id, id=segment_id).first()
        if not segment:
            return jsonify({'error': 'Segment not found'}), 404
        
        segment.user_rating = rating
        segment.user_feedback = feedback
        
        # Update story engagement score
        story = Story.query.get(story_id)
        if story:
            # Calculate average rating across all segments
            segments_with_ratings = StorySegment.query.filter(
                StorySegment.story_id == story_id,
                StorySegment.user_rating.isnot(None)
            ).all()
            
            if segments_with_ratings:
                avg_rating = sum(s.user_rating for s in segments_with_ratings) / len(segments_with_ratings)
                story.engagement_score = avg_rating / 5.0  # Normalize to 0-1
        
        db.session.commit()
        
        return jsonify({
            'message': 'Rating saved successfully',
            'segment': segment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


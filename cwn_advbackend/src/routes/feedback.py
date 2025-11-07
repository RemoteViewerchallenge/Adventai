from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
import hashlib
import json
from datetime import datetime, timedelta
from sqlalchemy import func, and_, or_
from ..models.feedback import (
    db, ContentFeedback, FeedbackSummary, BetaTester, FeedbackAnalytics,
    ContentType, FeedbackType, QualityAspect
)
from ..models.story import Story, StorySegment
import logging

logger = logging.getLogger(__name__)

feedback_bp = Blueprint('feedback', __name__)

def generate_content_hash(content, content_type):
    """Generate a hash for content to enable deduplication"""
    content_str = str(content)
    hash_input = f"{content_type}:{content_str}"
    return hashlib.sha256(hash_input.encode()).hexdigest()

@feedback_bp.route('/feedback', methods=['POST'])
@cross_origin()
def submit_feedback():
    """Submit feedback on AI-generated content"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['story_id', 'segment_id', 'content_type', 'user_id', 'feedback_type']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate enums
        try:
            content_type = ContentType(data['content_type'])
            feedback_type = FeedbackType(data['feedback_type'])
            quality_aspect = QualityAspect(data.get('quality_aspect', 'overall'))
        except ValueError as e:
            return jsonify({'error': f'Invalid enum value: {e}'}), 400
        
        # Get the story segment to extract content
        segment = StorySegment.query.get(data['segment_id'])
        if not segment:
            return jsonify({'error': 'Story segment not found'}), 404
        
        # Extract content based on type
        if content_type == ContentType.TEXT:
            content = segment.narrative_text
        elif content_type == ContentType.IMAGE:
            content = segment.image_data
        elif content_type == ContentType.AUDIO:
            content = segment.audio_data
        else:
            return jsonify({'error': 'Invalid content type'}), 400
        
        if not content:
            return jsonify({'error': f'No {content_type.value} content found for this segment'}), 404
        
        # Generate content hash
        content_hash = generate_content_hash(content, content_type.value)
        
        # Create feedback record
        feedback = ContentFeedback(
            story_id=data['story_id'],
            segment_id=data['segment_id'],
            content_type=content_type,
            content_hash=content_hash,
            user_id=data['user_id'],
            user_role=data.get('user_role', 'beta_tester'),
            feedback_type=feedback_type,
            quality_aspect=quality_aspect,
            rating=data.get('rating'),
            comment=data.get('comment'),
            is_appropriate=data.get('is_appropriate'),
            is_coherent=data.get('is_coherent'),
            is_creative=data.get('is_creative'),
            is_relevant=data.get('is_relevant'),
            image_quality_score=data.get('image_quality_score'),
            character_accuracy=data.get('character_accuracy'),
            scene_accuracy=data.get('scene_accuracy'),
            style_consistency=data.get('style_consistency'),
            grammar_score=data.get('grammar_score'),
            narrative_flow=data.get('narrative_flow'),
            character_voice=data.get('character_voice'),
            plot_coherence=data.get('plot_coherence'),
            suggested_improvements=data.get('suggested_improvements'),
            alternative_content=data.get('alternative_content'),
            model_name=data.get('model_name'),
            model_version=data.get('model_version'),
            generation_parameters=json.dumps(data.get('generation_parameters', {}))
        )
        
        db.session.add(feedback)
        
        # Update beta tester statistics
        tester = BetaTester.query.filter_by(user_id=data['user_id']).first()
        if tester:
            tester.total_feedback_given += 1
            tester.last_feedback_date = datetime.utcnow()
            
            if content_type == ContentType.TEXT:
                tester.text_feedback_count += 1
            elif content_type == ContentType.IMAGE:
                tester.image_feedback_count += 1
            elif content_type == ContentType.AUDIO:
                tester.audio_feedback_count += 1
        else:
            # Create new beta tester record
            tester = BetaTester(
                user_id=data['user_id'],
                email=data.get('email'),
                name=data.get('name'),
                experience_level=data.get('experience_level', 'beginner'),
                specialization=data.get('specialization'),
                preferred_genres=json.dumps(data.get('preferred_genres', [])),
                total_feedback_given=1,
                text_feedback_count=1 if content_type == ContentType.TEXT else 0,
                image_feedback_count=1 if content_type == ContentType.IMAGE else 0,
                audio_feedback_count=1 if content_type == ContentType.AUDIO else 0,
                last_feedback_date=datetime.utcnow()
            )
            db.session.add(tester)
        
        db.session.commit()
        
        # Update feedback summary asynchronously
        update_feedback_summary(content_hash, content_type)
        
        return jsonify({
            'message': 'Feedback submitted successfully',
            'feedback_id': feedback.id
        }), 201
        
    except Exception as e:
        logger.error(f"Error submitting feedback: {e}")
        db.session.rollback()
        return jsonify({'error': 'Failed to submit feedback'}), 500

@feedback_bp.route('/feedback/<int:story_id>', methods=['GET'])
@cross_origin()
def get_story_feedback(story_id):
    """Get all feedback for a specific story"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        content_type = request.args.get('content_type')
        
        query = ContentFeedback.query.filter_by(story_id=story_id)
        
        if content_type:
            try:
                content_type_enum = ContentType(content_type)
                query = query.filter_by(content_type=content_type_enum)
            except ValueError:
                return jsonify({'error': 'Invalid content type'}), 400
        
        feedback_list = query.order_by(ContentFeedback.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'feedback': [feedback.to_dict() for feedback in feedback_list.items],
            'total': feedback_list.total,
            'pages': feedback_list.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving story feedback: {e}")
        return jsonify({'error': 'Failed to retrieve feedback'}), 500

@feedback_bp.route('/feedback/segment/<int:segment_id>', methods=['GET'])
@cross_origin()
def get_segment_feedback(segment_id):
    """Get all feedback for a specific story segment"""
    try:
        content_type = request.args.get('content_type')
        
        query = ContentFeedback.query.filter_by(segment_id=segment_id)
        
        if content_type:
            try:
                content_type_enum = ContentType(content_type)
                query = query.filter_by(content_type=content_type_enum)
            except ValueError:
                return jsonify({'error': 'Invalid content type'}), 400
        
        feedback_list = query.order_by(ContentFeedback.created_at.desc()).all()
        
        return jsonify({
            'feedback': [feedback.to_dict() for feedback in feedback_list],
            'count': len(feedback_list)
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving segment feedback: {e}")
        return jsonify({'error': 'Failed to retrieve feedback'}), 500

@feedback_bp.route('/feedback/summary/<content_hash>', methods=['GET'])
@cross_origin()
def get_feedback_summary(content_hash):
    """Get aggregated feedback summary for specific content"""
    try:
        summary = FeedbackSummary.query.filter_by(content_hash=content_hash).first()
        
        if not summary:
            return jsonify({'error': 'No feedback summary found'}), 404
        
        return jsonify(summary.to_dict()), 200
        
    except Exception as e:
        logger.error(f"Error retrieving feedback summary: {e}")
        return jsonify({'error': 'Failed to retrieve feedback summary'}), 500

@feedback_bp.route('/feedback/analytics', methods=['GET'])
@cross_origin()
def get_feedback_analytics():
    """Get feedback analytics and insights"""
    try:
        period_type = request.args.get('period', 'weekly')
        content_type = request.args.get('content_type')
        model_name = request.args.get('model_name')
        
        query = FeedbackAnalytics.query.filter_by(period_type=period_type)
        
        if content_type:
            try:
                content_type_enum = ContentType(content_type)
                query = query.filter_by(content_type=content_type_enum)
            except ValueError:
                return jsonify({'error': 'Invalid content type'}), 400
        
        if model_name:
            query = query.filter_by(model_name=model_name)
        
        analytics = query.order_by(FeedbackAnalytics.period_start.desc()).limit(10).all()
        
        return jsonify({
            'analytics': [analytic.to_dict() for analytic in analytics],
            'count': len(analytics)
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving feedback analytics: {e}")
        return jsonify({'error': 'Failed to retrieve analytics'}), 500

@feedback_bp.route('/feedback/testers', methods=['GET'])
@cross_origin()
def get_beta_testers():
    """Get beta tester information and statistics"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        active_only = request.args.get('active_only', 'true').lower() == 'true'
        
        query = BetaTester.query
        
        if active_only:
            query = query.filter_by(is_active=True)
        
        testers = query.order_by(BetaTester.total_feedback_given.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'testers': [tester.to_dict() for tester in testers.items],
            'total': testers.total,
            'pages': testers.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving beta testers: {e}")
        return jsonify({'error': 'Failed to retrieve beta testers'}), 500

@feedback_bp.route('/feedback/testers/<user_id>', methods=['GET'])
@cross_origin()
def get_beta_tester(user_id):
    """Get specific beta tester information"""
    try:
        tester = BetaTester.query.filter_by(user_id=user_id).first()
        
        if not tester:
            return jsonify({'error': 'Beta tester not found'}), 404
        
        # Get recent feedback from this tester
        recent_feedback = ContentFeedback.query.filter_by(user_id=user_id)\
            .order_by(ContentFeedback.created_at.desc()).limit(10).all()
        
        return jsonify({
            'tester': tester.to_dict(),
            'recent_feedback': [feedback.to_dict() for feedback in recent_feedback]
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving beta tester: {e}")
        return jsonify({'error': 'Failed to retrieve beta tester'}), 500

@feedback_bp.route('/feedback/testers/<user_id>', methods=['PUT'])
@cross_origin()
def update_beta_tester(user_id):
    """Update beta tester information"""
    try:
        data = request.get_json()
        
        tester = BetaTester.query.filter_by(user_id=user_id).first()
        
        if not tester:
            return jsonify({'error': 'Beta tester not found'}), 404
        
        # Update allowed fields
        allowed_fields = [
            'email', 'name', 'experience_level', 'specialization', 
            'preferred_genres', 'is_active', 'is_verified'
        ]
        
        for field in allowed_fields:
            if field in data:
                if field == 'preferred_genres':
                    setattr(tester, field, json.dumps(data[field]))
                else:
                    setattr(tester, field, data[field])
        
        if data.get('is_verified') and not tester.verification_date:
            tester.verification_date = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Beta tester updated successfully',
            'tester': tester.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Error updating beta tester: {e}")
        db.session.rollback()
        return jsonify({'error': 'Failed to update beta tester'}), 500

@feedback_bp.route('/feedback/stats', methods=['GET'])
@cross_origin()
def get_feedback_stats():
    """Get overall feedback statistics"""
    try:
        # Overall statistics
        total_feedback = ContentFeedback.query.count()
        total_testers = BetaTester.query.filter_by(is_active=True).count()
        
        # Content type breakdown
        text_feedback = ContentFeedback.query.filter_by(content_type=ContentType.TEXT).count()
        image_feedback = ContentFeedback.query.filter_by(content_type=ContentType.IMAGE).count()
        audio_feedback = ContentFeedback.query.filter_by(content_type=ContentType.AUDIO).count()
        
        # Average ratings
        avg_rating = db.session.query(func.avg(ContentFeedback.rating))\
            .filter(ContentFeedback.rating.isnot(None)).scalar()
        
        # Recent activity (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_feedback = ContentFeedback.query.filter(
            ContentFeedback.created_at >= week_ago
        ).count()
        
        # Top issues (most common negative feedback)
        flagged_content = ContentFeedback.query.filter_by(feedback_type=FeedbackType.FLAG).count()
        
        return jsonify({
            'total_feedback': total_feedback,
            'total_active_testers': total_testers,
            'content_breakdown': {
                'text': text_feedback,
                'image': image_feedback,
                'audio': audio_feedback
            },
            'average_rating': float(avg_rating) if avg_rating else 0.0,
            'recent_feedback_7days': recent_feedback,
            'flagged_content': flagged_content
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving feedback stats: {e}")
        return jsonify({'error': 'Failed to retrieve feedback statistics'}), 500

@feedback_bp.route('/feedback/<int:feedback_id>/review', methods=['POST'])
@cross_origin()
def review_feedback(feedback_id):
    """Mark feedback as reviewed by a moderator"""
    try:
        data = request.get_json()
        
        feedback = ContentFeedback.query.get(feedback_id)
        if not feedback:
            return jsonify({'error': 'Feedback not found'}), 404
        
        feedback.is_reviewed = True
        feedback.reviewer_id = data.get('reviewer_id')
        feedback.review_notes = data.get('review_notes')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Feedback marked as reviewed',
            'feedback': feedback.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Error reviewing feedback: {e}")
        db.session.rollback()
        return jsonify({'error': 'Failed to review feedback'}), 500

def update_feedback_summary(content_hash, content_type):
    """Update or create feedback summary for content"""
    try:
        summary = FeedbackSummary.query.filter_by(
            content_hash=content_hash,
            content_type=content_type
        ).first()
        
        if not summary:
            summary = FeedbackSummary(
                content_hash=content_hash,
                content_type=content_type
            )
            db.session.add(summary)
        
        # Get all feedback for this content
        feedback_list = ContentFeedback.query.filter_by(
            content_hash=content_hash,
            content_type=content_type
        ).all()
        
        if not feedback_list:
            return
        
        # Calculate aggregated metrics
        ratings = [f.rating for f in feedback_list if f.rating is not None]
        summary.total_ratings = len(ratings)
        summary.average_rating = sum(ratings) / len(ratings) if ratings else 0.0
        
        # Boolean field averages
        bool_fields = ['is_appropriate', 'is_coherent', 'is_creative', 'is_relevant']
        for field in bool_fields:
            values = [getattr(f, field) for f in feedback_list if getattr(f, field) is not None]
            if values:
                avg_value = sum(values) / len(values)
                setattr(summary, f"{field.replace('is_', '')}_score", avg_value)
        
        # Content-specific metrics
        if content_type == ContentType.IMAGE:
            image_fields = ['image_quality_score', 'character_accuracy', 'scene_accuracy', 'style_consistency']
            for field in image_fields:
                values = [getattr(f, field) for f in feedback_list if getattr(f, field) is not None]
                if values:
                    avg_value = sum(values) / len(values)
                    setattr(summary, f"{field.replace('_score', '')}_avg", avg_value)
        
        elif content_type == ContentType.TEXT:
            text_fields = ['grammar_score', 'narrative_flow', 'character_voice', 'plot_coherence']
            for field in text_fields:
                values = [getattr(f, field) for f in feedback_list if getattr(f, field) is not None]
                if values:
                    avg_value = sum(values) / len(values)
                    setattr(summary, f"{field}_avg", avg_value)
        
        # Feedback counts
        summary.positive_feedback_count = len([f for f in feedback_list if f.rating and f.rating >= 4])
        summary.negative_feedback_count = len([f for f in feedback_list if f.rating and f.rating <= 2])
        summary.flag_count = len([f for f in feedback_list if f.feedback_type == FeedbackType.FLAG])
        
        # Common issues and suggestions
        issues = []
        suggestions = []
        for f in feedback_list:
            if f.comment and f.rating and f.rating <= 2:
                issues.append(f.comment)
            if f.suggested_improvements:
                suggestions.append(f.suggested_improvements)
        
        summary.common_issues = json.dumps(issues[:10])  # Top 10 issues
        summary.improvement_suggestions = json.dumps(suggestions[:10])  # Top 10 suggestions
        
        db.session.commit()
        
    except Exception as e:
        logger.error(f"Error updating feedback summary: {e}")
        db.session.rollback()


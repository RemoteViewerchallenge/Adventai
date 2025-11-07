from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from enum import Enum
import json

db = SQLAlchemy()

class ContentType(Enum):
    """Types of AI-generated content that can be rated"""
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"

class FeedbackType(Enum):
    """Types of feedback"""
    RATING = "rating"
    COMMENT = "comment"
    FLAG = "flag"
    SUGGESTION = "suggestion"

class QualityAspect(Enum):
    """Different aspects of content quality"""
    OVERALL = "overall"
    RELEVANCE = "relevance"
    CREATIVITY = "creativity"
    COHERENCE = "coherence"
    VISUAL_QUALITY = "visual_quality"
    CHARACTER_CONSISTENCY = "character_consistency"
    STORY_FLOW = "story_flow"
    TECHNICAL_QUALITY = "technical_quality"

class ContentFeedback(db.Model):
    """Feedback on AI-generated content"""
    __tablename__ = 'content_feedback'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Content identification
    story_id = db.Column(db.Integer, db.ForeignKey('stories.id'), nullable=False)
    segment_id = db.Column(db.Integer, db.ForeignKey('story_segments.id'), nullable=False)
    content_type = db.Column(db.Enum(ContentType), nullable=False)
    content_hash = db.Column(db.String(64), nullable=False)  # Hash of the content for deduplication
    
    # User information
    user_id = db.Column(db.String(100), nullable=False)  # Beta tester ID
    user_role = db.Column(db.String(50), default='beta_tester')  # beta_tester, moderator, admin
    
    # Feedback details
    feedback_type = db.Column(db.Enum(FeedbackType), nullable=False)
    quality_aspect = db.Column(db.Enum(QualityAspect), nullable=False)
    rating = db.Column(db.Integer)  # 1-5 scale for ratings
    comment = db.Column(db.Text)
    
    # Specific feedback categories
    is_appropriate = db.Column(db.Boolean)  # Content appropriateness
    is_coherent = db.Column(db.Boolean)  # Logical consistency
    is_creative = db.Column(db.Boolean)  # Creative quality
    is_relevant = db.Column(db.Boolean)  # Relevance to story context
    
    # Technical feedback for images
    image_quality_score = db.Column(db.Integer)  # 1-5 for image technical quality
    character_accuracy = db.Column(db.Integer)  # 1-5 for character representation accuracy
    scene_accuracy = db.Column(db.Integer)  # 1-5 for scene representation accuracy
    style_consistency = db.Column(db.Integer)  # 1-5 for style consistency
    
    # Technical feedback for text
    grammar_score = db.Column(db.Integer)  # 1-5 for grammar quality
    narrative_flow = db.Column(db.Integer)  # 1-5 for story flow
    character_voice = db.Column(db.Integer)  # 1-5 for character voice consistency
    plot_coherence = db.Column(db.Integer)  # 1-5 for plot coherence
    
    # Improvement suggestions
    suggested_improvements = db.Column(db.Text)
    alternative_content = db.Column(db.Text)  # User-suggested alternative
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # AI model information
    model_name = db.Column(db.String(100))
    model_version = db.Column(db.String(50))
    generation_parameters = db.Column(db.Text)  # JSON string of parameters used
    
    # Feedback status
    is_reviewed = db.Column(db.Boolean, default=False)
    reviewer_id = db.Column(db.String(100))
    review_notes = db.Column(db.Text)
    
    def to_dict(self):
        """Convert feedback to dictionary"""
        return {
            'id': self.id,
            'story_id': self.story_id,
            'segment_id': self.segment_id,
            'content_type': self.content_type.value,
            'content_hash': self.content_hash,
            'user_id': self.user_id,
            'user_role': self.user_role,
            'feedback_type': self.feedback_type.value,
            'quality_aspect': self.quality_aspect.value,
            'rating': self.rating,
            'comment': self.comment,
            'is_appropriate': self.is_appropriate,
            'is_coherent': self.is_coherent,
            'is_creative': self.is_creative,
            'is_relevant': self.is_relevant,
            'image_quality_score': self.image_quality_score,
            'character_accuracy': self.character_accuracy,
            'scene_accuracy': self.scene_accuracy,
            'style_consistency': self.style_consistency,
            'grammar_score': self.grammar_score,
            'narrative_flow': self.narrative_flow,
            'character_voice': self.character_voice,
            'plot_coherence': self.plot_coherence,
            'suggested_improvements': self.suggested_improvements,
            'alternative_content': self.alternative_content,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'model_name': self.model_name,
            'model_version': self.model_version,
            'generation_parameters': json.loads(self.generation_parameters) if self.generation_parameters else None,
            'is_reviewed': self.is_reviewed,
            'reviewer_id': self.reviewer_id,
            'review_notes': self.review_notes
        }

class FeedbackSummary(db.Model):
    """Aggregated feedback summary for content optimization"""
    __tablename__ = 'feedback_summary'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Content identification
    content_type = db.Column(db.Enum(ContentType), nullable=False)
    content_hash = db.Column(db.String(64), nullable=False)
    
    # Aggregated ratings
    total_ratings = db.Column(db.Integer, default=0)
    average_rating = db.Column(db.Float, default=0.0)
    
    # Quality scores
    appropriateness_score = db.Column(db.Float, default=0.0)
    coherence_score = db.Column(db.Float, default=0.0)
    creativity_score = db.Column(db.Float, default=0.0)
    relevance_score = db.Column(db.Float, default=0.0)
    
    # Image-specific scores
    image_quality_avg = db.Column(db.Float)
    character_accuracy_avg = db.Column(db.Float)
    scene_accuracy_avg = db.Column(db.Float)
    style_consistency_avg = db.Column(db.Float)
    
    # Text-specific scores
    grammar_score_avg = db.Column(db.Float)
    narrative_flow_avg = db.Column(db.Float)
    character_voice_avg = db.Column(db.Float)
    plot_coherence_avg = db.Column(db.Float)
    
    # Feedback counts
    positive_feedback_count = db.Column(db.Integer, default=0)
    negative_feedback_count = db.Column(db.Integer, default=0)
    flag_count = db.Column(db.Integer, default=0)
    
    # Common issues and suggestions
    common_issues = db.Column(db.Text)  # JSON array of common issues
    improvement_suggestions = db.Column(db.Text)  # JSON array of suggestions
    
    # Model performance tracking
    model_name = db.Column(db.String(100))
    model_version = db.Column(db.String(50))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert summary to dictionary"""
        return {
            'id': self.id,
            'content_type': self.content_type.value,
            'content_hash': self.content_hash,
            'total_ratings': self.total_ratings,
            'average_rating': self.average_rating,
            'appropriateness_score': self.appropriateness_score,
            'coherence_score': self.coherence_score,
            'creativity_score': self.creativity_score,
            'relevance_score': self.relevance_score,
            'image_quality_avg': self.image_quality_avg,
            'character_accuracy_avg': self.character_accuracy_avg,
            'scene_accuracy_avg': self.scene_accuracy_avg,
            'style_consistency_avg': self.style_consistency_avg,
            'grammar_score_avg': self.grammar_score_avg,
            'narrative_flow_avg': self.narrative_flow_avg,
            'character_voice_avg': self.character_voice_avg,
            'plot_coherence_avg': self.plot_coherence_avg,
            'positive_feedback_count': self.positive_feedback_count,
            'negative_feedback_count': self.negative_feedback_count,
            'flag_count': self.flag_count,
            'common_issues': json.loads(self.common_issues) if self.common_issues else [],
            'improvement_suggestions': json.loads(self.improvement_suggestions) if self.improvement_suggestions else [],
            'model_name': self.model_name,
            'model_version': self.model_version,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class BetaTester(db.Model):
    """Beta tester information and statistics"""
    __tablename__ = 'beta_testers'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(255))
    name = db.Column(db.String(100))
    
    # Tester profile
    experience_level = db.Column(db.String(50))  # beginner, intermediate, expert
    specialization = db.Column(db.String(100))  # writing, art, gaming, etc.
    preferred_genres = db.Column(db.Text)  # JSON array of preferred story genres
    
    # Feedback statistics
    total_feedback_given = db.Column(db.Integer, default=0)
    text_feedback_count = db.Column(db.Integer, default=0)
    image_feedback_count = db.Column(db.Integer, default=0)
    audio_feedback_count = db.Column(db.Integer, default=0)
    
    # Quality metrics
    feedback_helpfulness_score = db.Column(db.Float, default=0.0)  # Rated by moderators
    consistency_score = db.Column(db.Float, default=0.0)  # Consistency in ratings
    
    # Engagement metrics
    last_feedback_date = db.Column(db.DateTime)
    total_session_time = db.Column(db.Integer, default=0)  # Minutes
    stories_tested = db.Column(db.Integer, default=0)
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    verification_date = db.Column(db.DateTime)
    
    # Timestamps
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert beta tester to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'email': self.email,
            'name': self.name,
            'experience_level': self.experience_level,
            'specialization': self.specialization,
            'preferred_genres': json.loads(self.preferred_genres) if self.preferred_genres else [],
            'total_feedback_given': self.total_feedback_given,
            'text_feedback_count': self.text_feedback_count,
            'image_feedback_count': self.image_feedback_count,
            'audio_feedback_count': self.audio_feedback_count,
            'feedback_helpfulness_score': self.feedback_helpfulness_score,
            'consistency_score': self.consistency_score,
            'last_feedback_date': self.last_feedback_date.isoformat() if self.last_feedback_date else None,
            'total_session_time': self.total_session_time,
            'stories_tested': self.stories_tested,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'verification_date': self.verification_date.isoformat() if self.verification_date else None,
            'joined_at': self.joined_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class FeedbackAnalytics(db.Model):
    """Analytics and insights from feedback data"""
    __tablename__ = 'feedback_analytics'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Time period
    period_start = db.Column(db.DateTime, nullable=False)
    period_end = db.Column(db.DateTime, nullable=False)
    period_type = db.Column(db.String(20), nullable=False)  # daily, weekly, monthly
    
    # Content type
    content_type = db.Column(db.Enum(ContentType), nullable=False)
    
    # Model performance metrics
    model_name = db.Column(db.String(100))
    average_rating = db.Column(db.Float)
    total_feedback_count = db.Column(db.Integer)
    improvement_trend = db.Column(db.Float)  # Positive/negative trend
    
    # Quality metrics
    quality_scores = db.Column(db.Text)  # JSON object with detailed scores
    
    # Issue tracking
    top_issues = db.Column(db.Text)  # JSON array of most common issues
    resolution_rate = db.Column(db.Float)  # Percentage of issues addressed
    
    # User engagement
    active_testers = db.Column(db.Integer)
    feedback_per_tester = db.Column(db.Float)
    
    # Recommendations
    recommended_actions = db.Column(db.Text)  # JSON array of recommended improvements
    priority_level = db.Column(db.String(20))  # low, medium, high, critical
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert analytics to dictionary"""
        return {
            'id': self.id,
            'period_start': self.period_start.isoformat(),
            'period_end': self.period_end.isoformat(),
            'period_type': self.period_type,
            'content_type': self.content_type.value,
            'model_name': self.model_name,
            'average_rating': self.average_rating,
            'total_feedback_count': self.total_feedback_count,
            'improvement_trend': self.improvement_trend,
            'quality_scores': json.loads(self.quality_scores) if self.quality_scores else {},
            'top_issues': json.loads(self.top_issues) if self.top_issues else [],
            'resolution_rate': self.resolution_rate,
            'active_testers': self.active_testers,
            'feedback_per_tester': self.feedback_per_tester,
            'recommended_actions': json.loads(self.recommended_actions) if self.recommended_actions else [],
            'priority_level': self.priority_level,
            'created_at': self.created_at.isoformat()
        }


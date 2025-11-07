import { useState, useEffect } from 'react';
import { Star, ThumbsUp, ThumbsDown, Flag, MessageSquare, TrendingUp, Users, BarChart3 } from 'lucide-react';

// Feedback Form Component
export const FeedbackForm = ({ 
  storyId, 
  segmentId, 
  contentType, 
  content, 
  userId, 
  onSubmit, 
  onClose 
}) => {
  const [feedback, setFeedback] = useState({
    rating: 0,
    comment: '',
    feedbackType: 'rating',
    qualityAspect: 'overall',
    isAppropriate: null,
    isCoherent: null,
    isCreative: null,
    isRelevant: null,
    // Image-specific fields
    imageQualityScore: null,
    characterAccuracy: null,
    sceneAccuracy: null,
    styleConsistency: null,
    // Text-specific fields
    grammarScore: null,
    narrativeFlow: null,
    characterVoice: null,
    plotCoherence: null,
    suggestedImprovements: '',
    alternativeContent: ''
  });

  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleRatingClick = (rating) => {
    setFeedback(prev => ({ ...prev, rating }));
  };

  const handleBooleanField = (field, value) => {
    setFeedback(prev => ({ ...prev, [field]: value }));
  };

  const handleScoreField = (field, score) => {
    setFeedback(prev => ({ ...prev, [field]: score }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      const feedbackData = {
        story_id: storyId,
        segment_id: segmentId,
        content_type: contentType,
        user_id: userId,
        feedback_type: feedback.feedbackType,
        quality_aspect: feedback.qualityAspect,
        rating: feedback.rating || null,
        comment: feedback.comment || null,
        is_appropriate: feedback.isAppropriate,
        is_coherent: feedback.isCoherent,
        is_creative: feedback.isCreative,
        is_relevant: feedback.isRelevant,
        suggested_improvements: feedback.suggestedImprovements || null,
        alternative_content: feedback.alternativeContent || null
      };

      // Add content-specific fields
      if (contentType === 'image') {
        feedbackData.image_quality_score = feedback.imageQualityScore;
        feedbackData.character_accuracy = feedback.characterAccuracy;
        feedbackData.scene_accuracy = feedback.sceneAccuracy;
        feedbackData.style_consistency = feedback.styleConsistency;
      } else if (contentType === 'text') {
        feedbackData.grammar_score = feedback.grammarScore;
        feedbackData.narrative_flow = feedback.narrativeFlow;
        feedbackData.character_voice = feedback.characterVoice;
        feedbackData.plot_coherence = feedback.plotCoherence;
      }

      const response = await fetch('/api/feedback', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(feedbackData),
      });

      if (response.ok) {
        onSubmit && onSubmit();
        onClose && onClose();
      } else {
        throw new Error('Failed to submit feedback');
      }
    } catch (error) {
      console.error('Error submitting feedback:', error);
      alert('Failed to submit feedback. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const StarRating = ({ value, onChange, label }) => (
    <div className="flex items-center space-x-2">
      <span className="text-sm font-medium text-gray-700 w-32">{label}:</span>
      <div className="flex space-x-1">
        {[1, 2, 3, 4, 5].map((star) => (
          <button
            key={star}
            type="button"
            onClick={() => onChange(star)}
            className={`p-1 ${
              star <= value ? 'text-yellow-400' : 'text-gray-300'
            } hover:text-yellow-400 transition-colors`}
          >
            <Star className="w-5 h-5 fill-current" />
          </button>
        ))}
      </div>
    </div>
  );

  const BooleanField = ({ field, label, value, onChange }) => (
    <div className="flex items-center justify-between">
      <span className="text-sm font-medium text-gray-700">{label}</span>
      <div className="flex space-x-2">
        <button
          type="button"
          onClick={() => onChange(field, true)}
          className={`p-2 rounded ${
            value === true ? 'bg-green-100 text-green-600' : 'bg-gray-100 text-gray-400'
          } hover:bg-green-100 hover:text-green-600 transition-colors`}
        >
          <ThumbsUp className="w-4 h-4" />
        </button>
        <button
          type="button"
          onClick={() => onChange(field, false)}
          className={`p-2 rounded ${
            value === false ? 'bg-red-100 text-red-600' : 'bg-gray-100 text-gray-400'
          } hover:bg-red-100 hover:text-red-600 transition-colors`}
        >
          <ThumbsDown className="w-4 h-4" />
        </button>
      </div>
    </div>
  );

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-bold text-gray-900">
            Provide Feedback - {contentType.charAt(0).toUpperCase() + contentType.slice(1)}
          </h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            ×
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Overall Rating */}
          <div>
            <StarRating
              value={feedback.rating}
              onChange={(rating) => handleRatingClick(rating)}
              label="Overall Rating"
            />
          </div>

          {/* Feedback Type */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Feedback Type
            </label>
            <select
              value={feedback.feedbackType}
              onChange={(e) => setFeedback(prev => ({ ...prev, feedbackType: e.target.value }))}
              className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="rating">Rating</option>
              <option value="comment">Comment</option>
              <option value="flag">Flag Issue</option>
              <option value="suggestion">Suggestion</option>
            </select>
          </div>

          {/* Quality Aspects */}
          <div className="space-y-3">
            <h3 className="text-sm font-medium text-gray-700">Quality Assessment</h3>
            <BooleanField
              field="isAppropriate"
              label="Appropriate Content"
              value={feedback.isAppropriate}
              onChange={handleBooleanField}
            />
            <BooleanField
              field="isCoherent"
              label="Coherent & Logical"
              value={feedback.isCoherent}
              onChange={handleBooleanField}
            />
            <BooleanField
              field="isCreative"
              label="Creative & Engaging"
              value={feedback.isCreative}
              onChange={handleBooleanField}
            />
            <BooleanField
              field="isRelevant"
              label="Relevant to Story"
              value={feedback.isRelevant}
              onChange={handleBooleanField}
            />
          </div>

          {/* Content-Specific Ratings */}
          {contentType === 'image' && (
            <div className="space-y-3">
              <h3 className="text-sm font-medium text-gray-700">Image Quality</h3>
              <StarRating
                value={feedback.imageQualityScore || 0}
                onChange={(score) => handleScoreField('imageQualityScore', score)}
                label="Technical Quality"
              />
              <StarRating
                value={feedback.characterAccuracy || 0}
                onChange={(score) => handleScoreField('characterAccuracy', score)}
                label="Character Accuracy"
              />
              <StarRating
                value={feedback.sceneAccuracy || 0}
                onChange={(score) => handleScoreField('sceneAccuracy', score)}
                label="Scene Accuracy"
              />
              <StarRating
                value={feedback.styleConsistency || 0}
                onChange={(score) => handleScoreField('styleConsistency', score)}
                label="Style Consistency"
              />
            </div>
          )}

          {contentType === 'text' && (
            <div className="space-y-3">
              <h3 className="text-sm font-medium text-gray-700">Text Quality</h3>
              <StarRating
                value={feedback.grammarScore || 0}
                onChange={(score) => handleScoreField('grammarScore', score)}
                label="Grammar & Style"
              />
              <StarRating
                value={feedback.narrativeFlow || 0}
                onChange={(score) => handleScoreField('narrativeFlow', score)}
                label="Narrative Flow"
              />
              <StarRating
                value={feedback.characterVoice || 0}
                onChange={(score) => handleScoreField('characterVoice', score)}
                label="Character Voice"
              />
              <StarRating
                value={feedback.plotCoherence || 0}
                onChange={(score) => handleScoreField('plotCoherence', score)}
                label="Plot Coherence"
              />
            </div>
          )}

          {/* Comments */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Comments
            </label>
            <textarea
              value={feedback.comment}
              onChange={(e) => setFeedback(prev => ({ ...prev, comment: e.target.value }))}
              rows={3}
              className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Share your thoughts about this content..."
            />
          </div>

          {/* Improvement Suggestions */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Suggested Improvements
            </label>
            <textarea
              value={feedback.suggestedImprovements}
              onChange={(e) => setFeedback(prev => ({ ...prev, suggestedImprovements: e.target.value }))}
              rows={2}
              className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="How could this content be improved?"
            />
          </div>

          {/* Alternative Content */}
          {contentType === 'text' && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Alternative Text (Optional)
              </label>
              <textarea
                value={feedback.alternativeContent}
                onChange={(e) => setFeedback(prev => ({ ...prev, alternativeContent: e.target.value }))}
                rows={3}
                className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Suggest alternative text..."
              />
            </div>
          )}

          {/* Submit Buttons */}
          <div className="flex justify-end space-x-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-gray-600 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting || feedback.rating === 0}
              className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {isSubmitting ? 'Submitting...' : 'Submit Feedback'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

// Feedback Display Component
export const FeedbackDisplay = ({ storyId, segmentId, contentType }) => {
  const [feedback, setFeedback] = useState([]);
  const [loading, setLoading] = useState(true);
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    fetchFeedback();
  }, [segmentId, contentType]);

  const fetchFeedback = async () => {
    try {
      setLoading(true);
      const response = await fetch(`/api/feedback/segment/${segmentId}?content_type=${contentType}`);
      if (response.ok) {
        const data = await response.json();
        setFeedback(data.feedback);
      }
    } catch (error) {
      console.error('Error fetching feedback:', error);
    } finally {
      setLoading(false);
    }
  };

  const averageRating = feedback.length > 0 
    ? feedback.filter(f => f.rating).reduce((sum, f) => sum + f.rating, 0) / feedback.filter(f => f.rating).length
    : 0;

  if (loading) {
    return <div className="text-center py-4">Loading feedback...</div>;
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">
          Community Feedback - {contentType.charAt(0).toUpperCase() + contentType.slice(1)}
        </h3>
        <div className="flex items-center space-x-2">
          <div className="flex items-center">
            <Star className="w-5 h-5 text-yellow-400 fill-current" />
            <span className="ml-1 text-sm font-medium">
              {averageRating.toFixed(1)} ({feedback.filter(f => f.rating).length} ratings)
            </span>
          </div>
        </div>
      </div>

      {feedback.length === 0 ? (
        <p className="text-gray-500 text-center py-8">
          No feedback yet. Be the first to share your thoughts!
        </p>
      ) : (
        <div className="space-y-4">
          {feedback.slice(0, 5).map((item) => (
            <div key={item.id} className="border-l-4 border-blue-200 pl-4 py-2">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center space-x-2">
                  {item.rating && (
                    <div className="flex items-center">
                      {[...Array(5)].map((_, i) => (
                        <Star
                          key={i}
                          className={`w-4 h-4 ${
                            i < item.rating ? 'text-yellow-400 fill-current' : 'text-gray-300'
                          }`}
                        />
                      ))}
                    </div>
                  )}
                  <span className="text-sm text-gray-500">
                    {new Date(item.created_at).toLocaleDateString()}
                  </span>
                </div>
                <span className="text-xs bg-gray-100 px-2 py-1 rounded">
                  {item.feedback_type}
                </span>
              </div>
              
              {item.comment && (
                <p className="text-gray-700 text-sm mb-2">{item.comment}</p>
              )}
              
              {item.suggested_improvements && (
                <div className="bg-blue-50 p-2 rounded text-sm">
                  <span className="font-medium text-blue-800">Suggestion: </span>
                  <span className="text-blue-700">{item.suggested_improvements}</span>
                </div>
              )}
            </div>
          ))}
          
          {feedback.length > 5 && (
            <button className="text-blue-600 hover:text-blue-800 text-sm font-medium">
              View all {feedback.length} feedback items →
            </button>
          )}
        </div>
      )}
    </div>
  );
};

// Feedback Analytics Dashboard
export const FeedbackAnalytics = ({ userRole = 'beta_tester' }) => {
  const [stats, setStats] = useState(null);
  const [analytics, setAnalytics] = useState([]);
  const [testers, setTesters] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      
      // Fetch overall stats
      const statsResponse = await fetch('/api/feedback/stats');
      if (statsResponse.ok) {
        const statsData = await statsResponse.json();
        setStats(statsData);
      }

      // Fetch analytics data
      const analyticsResponse = await fetch('/api/feedback/analytics?period=weekly');
      if (analyticsResponse.ok) {
        const analyticsData = await analyticsResponse.json();
        setAnalytics(analyticsData.analytics);
      }

      // Fetch beta testers (if moderator/admin)
      if (userRole === 'moderator' || userRole === 'admin') {
        const testersResponse = await fetch('/api/feedback/testers?per_page=10');
        if (testersResponse.ok) {
          const testersData = await testersResponse.json();
          setTesters(testersData.testers);
        }
      }
    } catch (error) {
      console.error('Error fetching analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading analytics...</div>;
  }

  return (
    <div className="space-y-6">
      {/* Overview Stats */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <MessageSquare className="w-8 h-8 text-blue-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Feedback</p>
                <p className="text-2xl font-bold text-gray-900">{stats.total_feedback}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <Users className="w-8 h-8 text-green-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Active Testers</p>
                <p className="text-2xl font-bold text-gray-900">{stats.total_active_testers}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <Star className="w-8 h-8 text-yellow-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Avg Rating</p>
                <p className="text-2xl font-bold text-gray-900">{stats.average_rating.toFixed(1)}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <TrendingUp className="w-8 h-8 text-purple-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Recent (7d)</p>
                <p className="text-2xl font-bold text-gray-900">{stats.recent_feedback_7days}</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Content Breakdown */}
      {stats && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Content Type Breakdown</h3>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">{stats.content_breakdown.text}</div>
              <div className="text-sm text-gray-600">Text Feedback</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">{stats.content_breakdown.image}</div>
              <div className="text-sm text-gray-600">Image Feedback</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-600">{stats.content_breakdown.audio}</div>
              <div className="text-sm text-gray-600">Audio Feedback</div>
            </div>
          </div>
        </div>
      )}

      {/* Top Beta Testers */}
      {testers.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Beta Testers</h3>
          <div className="space-y-3">
            {testers.map((tester) => (
              <div key={tester.id} className="flex items-center justify-between p-3 bg-gray-50 rounded">
                <div>
                  <div className="font-medium text-gray-900">{tester.name || tester.user_id}</div>
                  <div className="text-sm text-gray-600">
                    {tester.total_feedback_given} feedback items • {tester.experience_level}
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-sm font-medium text-gray-900">
                    Score: {tester.feedback_helpfulness_score.toFixed(1)}
                  </div>
                  <div className="text-xs text-gray-500">
                    Last active: {new Date(tester.last_feedback_date).toLocaleDateString()}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

// Main Feedback System Component
export const FeedbackSystem = ({ 
  storyId, 
  segmentId, 
  contentType, 
  content, 
  userId, 
  userRole = 'beta_tester',
  showAnalytics = false 
}) => {
  const [showFeedbackForm, setShowFeedbackForm] = useState(false);

  if (showAnalytics) {
    return <FeedbackAnalytics userRole={userRole} />;
  }

  return (
    <div className="space-y-6">
      {/* Feedback Button */}
      <div className="flex justify-end">
        <button
          onClick={() => setShowFeedbackForm(true)}
          className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
        >
          <MessageSquare className="w-4 h-4" />
          <span>Provide Feedback</span>
        </button>
      </div>

      {/* Feedback Display */}
      <FeedbackDisplay 
        storyId={storyId}
        segmentId={segmentId}
        contentType={contentType}
      />

      {/* Feedback Form Modal */}
      {showFeedbackForm && (
        <FeedbackForm
          storyId={storyId}
          segmentId={segmentId}
          contentType={contentType}
          content={content}
          userId={userId}
          onSubmit={() => {
            setShowFeedbackForm(false);
            // Refresh feedback display
            window.location.reload();
          }}
          onClose={() => setShowFeedbackForm(false)}
        />
      )}
    </div>
  );
};


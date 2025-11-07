import { useState, useEffect, useRef } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Textarea } from '@/components/ui/textarea.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { ArrowLeft, Send, Loader2, Image, Volume2, RotateCcw, Star, BookOpen } from 'lucide-react'

const StoryInterface = ({ user, onBack, initialStory = null }) => {
  const [story, setStory] = useState(initialStory)
  const [segments, setSegments] = useState([])
  const [userInput, setUserInput] = useState('')
  const [isGenerating, setIsGenerating] = useState(false)
  const [character, setCharacter] = useState(null)
  const [error, setError] = useState('')
  const [selectedSegment, setSelectedSegment] = useState(null)
  const [isRegenerating, setIsRegenerating] = useState(false)
  const segmentsEndRef = useRef(null)

  useEffect(() => {
    if (story) {
      loadStoryData()
    }
  }, [story])

  useEffect(() => {
    scrollToBottom()
  }, [segments])

  const scrollToBottom = () => {
    segmentsEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const loadStoryData = async () => {
    try {
      // Load full story with segments
      const storyResponse = await fetch(`/api/stories/${story.id}`)
      if (storyResponse.ok) {
        const storyData = await storyResponse.json()
        setStory(storyData.story)
        setSegments(storyData.segments || [])
      }

      // Load character data
      const characterResponse = await fetch(`/api/characters/${story.character_id}`)
      if (characterResponse.ok) {
        const characterData = await characterResponse.json()
        setCharacter(characterData)
      }
    } catch (error) {
      console.error('Failed to load story data:', error)
      setError('Failed to load story data')
    }
  }

  const continueStory = async () => {
    if (!userInput.trim()) return

    setIsGenerating(true)
    setError('')

    try {
      const response = await fetch(`/api/stories/${story.id}/continue`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_input: userInput.trim()
        })
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || 'Failed to continue story')
      }

      const newSegment = await response.json()
      setSegments(prev => [...prev, newSegment])
      setUserInput('')
      
      // Update story current segment
      setStory(prev => ({
        ...prev,
        current_segment: newSegment.segment_number,
        total_segments: prev.total_segments + 1
      }))

    } catch (err) {
      setError(err.message)
    } finally {
      setIsGenerating(false)
    }
  }

  const regenerateContent = async (segmentId, contentType) => {
    setIsRegenerating(true)
    setError('')

    try {
      const response = await fetch(`/api/stories/${story.id}/segments/${segmentId}/regenerate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content_type: contentType,
          style: character?.image_style || 'realistic',
          emotion: 'neutral'
        })
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || 'Failed to regenerate content')
      }

      const result = await response.json()
      
      // Update the segment in the segments array
      setSegments(prev => prev.map(segment => 
        segment.id === segmentId ? result.segment : segment
      ))

    } catch (err) {
      setError(err.message)
    } finally {
      setIsRegenerating(false)
    }
  }

  const rateSegment = async (segmentId, rating) => {
    try {
      await fetch(`/api/stories/${story.id}/rate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          segment_id: segmentId,
          rating: rating
        })
      })

      // Update local segment rating
      setSegments(prev => prev.map(segment => 
        segment.id === segmentId ? { ...segment, user_rating: rating } : segment
      ))
    } catch (error) {
      console.error('Failed to rate segment:', error)
    }
  }

  const playAudio = (audioUrl) => {
    if (audioUrl) {
      const audio = new Audio(audioUrl)
      audio.play().catch(error => {
        console.error('Failed to play audio:', error)
      })
    }
  }

  const SegmentCard = ({ segment, isLatest }) => (
    <Card className={`mb-4 ${isLatest ? 'bg-blue-50 border-blue-200' : 'bg-white'}`}>
      <CardContent className="p-4">
        {/* User Input */}
        {segment.user_input && (
          <div className="mb-3 p-3 bg-purple-50 rounded-lg border-l-4 border-purple-400">
            <p className="text-sm font-medium text-purple-800 mb-1">Your Choice:</p>
            <p className="text-purple-700">{segment.user_input}</p>
          </div>
        )}

        {/* Generated Image */}
        {segment.image_url && (
          <div className="mb-4">
            <img 
              src={segment.image_url} 
              alt={`Story segment ${segment.segment_number}`}
              className="w-full max-w-md mx-auto rounded-lg shadow-md"
            />
            <div className="flex justify-center mt-2 space-x-2">
              <Button 
                size="sm" 
                variant="outline"
                onClick={() => regenerateContent(segment.id, 'image')}
                disabled={isRegenerating}
              >
                <RotateCcw className="h-3 w-3 mr-1" />
                Regenerate Image
              </Button>
            </div>
          </div>
        )}

        {/* Narrative Text */}
        <div className="prose max-w-none mb-4">
          <p className="text-gray-800 leading-relaxed whitespace-pre-wrap">
            {segment.narrative_text}
          </p>
        </div>

        {/* Audio Controls */}
        {segment.audio_url && (
          <div className="mb-4 p-3 bg-green-50 rounded-lg">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-green-800">Audio Narration</span>
              <Button 
                size="sm" 
                variant="outline"
                onClick={() => playAudio(segment.audio_url)}
              >
                <Volume2 className="h-3 w-3 mr-1" />
                Play
              </Button>
            </div>
            <div className="flex justify-center mt-2 space-x-2">
              <Button 
                size="sm" 
                variant="outline"
                onClick={() => regenerateContent(segment.id, 'audio')}
                disabled={isRegenerating}
              >
                <RotateCcw className="h-3 w-3 mr-1" />
                Regenerate Audio
              </Button>
            </div>
          </div>
        )}

        {/* Segment Controls */}
        <div className="flex items-center justify-between pt-3 border-t">
          <div className="flex items-center space-x-2">
            <Badge variant="outline">Segment {segment.segment_number}</Badge>
            {segment.emotional_tone && (
              <Badge variant="secondary">{segment.emotional_tone}</Badge>
            )}
          </div>
          
          <div className="flex items-center space-x-2">
            {/* Rating */}
            <div className="flex items-center space-x-1">
              {[1, 2, 3, 4, 5].map(rating => (
                <button
                  key={rating}
                  onClick={() => rateSegment(segment.id, rating)}
                  className={`p-1 ${
                    segment.user_rating >= rating 
                      ? 'text-yellow-400' 
                      : 'text-gray-300 hover:text-yellow-300'
                  }`}
                >
                  <Star className="h-3 w-3" fill="currentColor" />
                </button>
              ))}
            </div>
            
            <Button 
              size="sm" 
              variant="outline"
              onClick={() => regenerateContent(segment.id, 'narrative')}
              disabled={isRegenerating}
            >
              <RotateCcw className="h-3 w-3 mr-1" />
              Regenerate Text
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  )

  if (!story) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 flex items-center justify-center">
        <div className="text-white text-center">
          <BookOpen className="h-16 w-16 mx-auto mb-4" />
          <h2 className="text-2xl font-bold mb-2">No Story Selected</h2>
          <p className="text-blue-200 mb-6">Please select a story from your dashboard</p>
          <Button onClick={onBack} className="bg-gradient-to-r from-purple-600 to-blue-600">
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Dashboard
          </Button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <Button 
              variant="ghost" 
              onClick={onBack}
            >
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Dashboard
            </Button>
            
            <div className="text-center">
              <h1 className="text-2xl font-bold text-gray-900">{story.title}</h1>
              {character && (
                <p className="text-gray-600">
                  {character.name} • {story.genre} • {segments.length} segments
                </p>
              )}
            </div>
            
            <div className="flex items-center space-x-2">
              <Badge variant="outline">{story.status}</Badge>
              {story.engagement_score > 0 && (
                <Badge variant="secondary">
                  <Star className="h-3 w-3 mr-1" />
                  {(story.engagement_score * 5).toFixed(1)}
                </Badge>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Story Content */}
      <div className="container mx-auto px-4 py-6 max-w-4xl">
        {/* Character Info */}
        {character && (
          <Card className="mb-6 bg-gradient-to-r from-purple-50 to-blue-50">
            <CardContent className="p-4">
              <div className="flex items-center space-x-4">
                {character.avatar_url && (
                  <img 
                    src={character.avatar_url} 
                    alt={character.name}
                    className="w-16 h-16 rounded-full object-cover"
                  />
                )}
                <div>
                  <h3 className="text-lg font-semibold">{character.name}</h3>
                  <p className="text-gray-600">
                    {character.age} year old {character.gender} • {character.career.replace('_', ' ')}
                  </p>
                  <div className="flex flex-wrap gap-1 mt-2">
                    {character.personality_traits?.slice(0, 4).map((trait, index) => (
                      <Badge key={index} variant="outline" className="text-xs">
                        {trait}
                      </Badge>
                    ))}
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Story Segments */}
        <div className="space-y-4 mb-6">
          {segments.map((segment, index) => (
            <SegmentCard 
              key={segment.id} 
              segment={segment} 
              isLatest={index === segments.length - 1}
            />
          ))}
          <div ref={segmentsEndRef} />
        </div>

        {/* Input Area */}
        <Card className="sticky bottom-4 bg-white shadow-lg">
          <CardContent className="p-4">
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  What do you do next?
                </label>
                <Textarea
                  value={userInput}
                  onChange={(e) => setUserInput(e.target.value)}
                  placeholder="Describe your character's action or choice..."
                  className="min-h-[100px]"
                  disabled={isGenerating}
                />
              </div>
              
              {error && (
                <div className="bg-red-50 border border-red-200 rounded p-3 text-red-700 text-sm">
                  {error}
                </div>
              )}
              
              <div className="flex justify-between items-center">
                <div className="text-sm text-gray-500">
                  {isGenerating && (
                    <div className="flex items-center">
                      <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                      Generating your next adventure...
                    </div>
                  )}
                  {isRegenerating && (
                    <div className="flex items-center">
                      <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                      Regenerating content...
                    </div>
                  )}
                </div>
                
                <Button 
                  onClick={continueStory}
                  disabled={isGenerating || !userInput.trim() || isRegenerating}
                  className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
                >
                  {isGenerating ? (
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  ) : (
                    <Send className="h-4 w-4 mr-2" />
                  )}
                  Continue Story
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default StoryInterface


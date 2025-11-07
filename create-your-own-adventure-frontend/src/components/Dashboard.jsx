import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { ArrowLeft, Plus, BookOpen, User, Clock, Star, Play } from 'lucide-react'

const Dashboard = ({ user, onBack, onStartStory, onCreateCharacter }) => {
  const [characters, setCharacters] = useState([])
  const [stories, setStories] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedCharacter, setSelectedCharacter] = useState(null)

  useEffect(() => {
    loadUserData()
  }, [user.id])

  const loadUserData = async () => {
    setLoading(true)
    try {
      // Load characters
      const charactersResponse = await fetch(`/api/characters/user/${user.id}`)
      if (charactersResponse.ok) {
        const charactersData = await charactersResponse.json()
        setCharacters(charactersData)
      }

      // Load stories
      const storiesResponse = await fetch(`/api/stories/user/${user.id}`)
      if (storiesResponse.ok) {
        const storiesData = await storiesResponse.json()
        setStories(storiesData)
      }
    } catch (error) {
      console.error('Failed to load user data:', error)
    } finally {
      setLoading(false)
    }
  }

  const startNewStory = async (characterId) => {
    try {
      const response = await fetch('/api/stories', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: user.id,
          character_id: characterId,
          title: `${characters.find(c => c.id === characterId)?.name}'s Adventure`,
          generate_images: true,
          generate_audio: true
        })
      })

      if (response.ok) {
        const storyData = await response.json()
        // Navigate to story interface with the new story
        onStartStory(storyData.story)
      }
    } catch (error) {
      console.error('Failed to start new story:', error)
    }
  }

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    })
  }

  const CharacterCard = ({ character }) => (
    <Card className="bg-white/10 border-white/20 text-white hover:bg-white/15 transition-colors">
      <CardHeader className="pb-3">
        <div className="flex items-center space-x-3">
          {character.avatar_url ? (
            <img 
              src={character.avatar_url} 
              alt={character.name}
              className="w-12 h-12 rounded-full object-cover"
            />
          ) : (
            <div className="w-12 h-12 bg-gray-600 rounded-full flex items-center justify-center">
              <User className="h-6 w-6 text-gray-400" />
            </div>
          )}
          <div>
            <CardTitle className="text-lg">{character.name}</CardTitle>
            <CardDescription className="text-blue-200">
              {character.age} year old {character.gender} • {character.career.replace('_', ' ')}
            </CardDescription>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-3">
        <div>
          <p className="text-sm text-blue-100 mb-2">Personality:</p>
          <div className="flex flex-wrap gap-1">
            {character.personality_traits?.slice(0, 3).map((trait, index) => (
              <Badge key={index} variant="outline" className="border-white/30 text-white text-xs">
                {trait}
              </Badge>
            ))}
          </div>
        </div>
        
        <div className="flex space-x-2">
          <Button 
            size="sm" 
            className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
            onClick={() => startNewStory(character.id)}
          >
            <Play className="h-3 w-3 mr-1" />
            New Story
          </Button>
          <Button 
            size="sm" 
            variant="outline"
            className="border-white/30 text-white hover:bg-white/10"
            onClick={() => setSelectedCharacter(character)}
          >
            View Details
          </Button>
        </div>
      </CardContent>
    </Card>
  )

  const StoryCard = ({ story }) => {
    const character = characters.find(c => c.id === story.character_id)
    
    return (
      <Card className="bg-white/10 border-white/20 text-white hover:bg-white/15 transition-colors">
        <CardHeader className="pb-3">
          <div className="flex justify-between items-start">
            <div>
              <CardTitle className="text-lg">{story.title}</CardTitle>
              <CardDescription className="text-blue-200">
                {character?.name} • {story.genre} • {story.total_segments} segments
              </CardDescription>
            </div>
            <Badge variant={story.status === 'active' ? 'default' : 'secondary'}>
              {story.status}
            </Badge>
          </div>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="flex items-center space-x-4 text-sm text-blue-100">
            <div className="flex items-center">
              <Clock className="h-3 w-3 mr-1" />
              {formatDate(story.last_activity)}
            </div>
            <div className="flex items-center">
              <BookOpen className="h-3 w-3 mr-1" />
              {story.total_words} words
            </div>
            {story.engagement_score > 0 && (
              <div className="flex items-center">
                <Star className="h-3 w-3 mr-1" />
                {(story.engagement_score * 5).toFixed(1)}
              </div>
            )}
          </div>
          
          <Button 
            size="sm" 
            className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
            onClick={() => onStartStory(story)}
          >
            <Play className="h-3 w-3 mr-1" />
            Continue Story
          </Button>
        </CardContent>
      </Card>
    )
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 flex items-center justify-center">
        <div className="text-white text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white mx-auto mb-4"></div>
          <p>Loading your adventures...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 p-4">
      <div className="container mx-auto max-w-6xl">
        <div className="flex items-center justify-between mb-6">
          <Button 
            variant="ghost" 
            className="text-white"
            onClick={onBack}
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Home
          </Button>
          
          <h1 className="text-3xl font-bold text-white">Your Adventure Dashboard</h1>
          
          <div className="space-x-2">
            <Button 
              onClick={onCreateCharacter}
              className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
            >
              <Plus className="h-4 w-4 mr-2" />
              New Character
            </Button>
          </div>
        </div>

        <Tabs defaultValue="characters" className="space-y-6">
          <TabsList className="bg-white/10 border-white/20">
            <TabsTrigger value="characters" className="data-[state=active]:bg-white/20 text-white">
              Characters ({characters.length})
            </TabsTrigger>
            <TabsTrigger value="stories" className="data-[state=active]:bg-white/20 text-white">
              Stories ({stories.length})
            </TabsTrigger>
          </TabsList>

          <TabsContent value="characters" className="space-y-4">
            {characters.length === 0 ? (
              <Card className="bg-white/10 border-white/20 text-white">
                <CardContent className="text-center py-12">
                  <User className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold mb-2">No Characters Yet</h3>
                  <p className="text-blue-200 mb-6">
                    Create your first character to begin your adventure journey
                  </p>
                  <Button 
                    onClick={onCreateCharacter}
                    className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
                  >
                    <Plus className="h-4 w-4 mr-2" />
                    Create Character
                  </Button>
                </CardContent>
              </Card>
            ) : (
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                {characters.map(character => (
                  <CharacterCard key={character.id} character={character} />
                ))}
              </div>
            )}
          </TabsContent>

          <TabsContent value="stories" className="space-y-4">
            {stories.length === 0 ? (
              <Card className="bg-white/10 border-white/20 text-white">
                <CardContent className="text-center py-12">
                  <BookOpen className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold mb-2">No Stories Yet</h3>
                  <p className="text-blue-200 mb-6">
                    Start your first adventure with one of your characters
                  </p>
                  {characters.length > 0 ? (
                    <Button 
                      onClick={() => startNewStory(characters[0].id)}
                      className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
                    >
                      <Play className="h-4 w-4 mr-2" />
                      Start Adventure
                    </Button>
                  ) : (
                    <Button 
                      onClick={onCreateCharacter}
                      className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
                    >
                      <Plus className="h-4 w-4 mr-2" />
                      Create Character First
                    </Button>
                  )}
                </CardContent>
              </Card>
            ) : (
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                {stories.map(story => (
                  <StoryCard key={story.id} story={story} />
                ))}
              </div>
            )}
          </TabsContent>
        </Tabs>

        {/* Character Detail Modal */}
        {selectedCharacter && (
          <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
            <Card className="bg-white/10 border-white/20 text-white max-w-2xl w-full max-h-[80vh] overflow-y-auto">
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div className="flex items-center space-x-3">
                    {selectedCharacter.avatar_url ? (
                      <img 
                        src={selectedCharacter.avatar_url} 
                        alt={selectedCharacter.name}
                        className="w-16 h-16 rounded-full object-cover"
                      />
                    ) : (
                      <div className="w-16 h-16 bg-gray-600 rounded-full flex items-center justify-center">
                        <User className="h-8 w-8 text-gray-400" />
                      </div>
                    )}
                    <div>
                      <CardTitle className="text-2xl">{selectedCharacter.name}</CardTitle>
                      <CardDescription className="text-blue-200">
                        {selectedCharacter.age} year old {selectedCharacter.gender}
                      </CardDescription>
                    </div>
                  </div>
                  <Button 
                    variant="ghost" 
                    onClick={() => setSelectedCharacter(null)}
                    className="text-white"
                  >
                    ×
                  </Button>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <h4 className="font-semibold mb-2">Background</h4>
                  <p className="text-blue-100 text-sm">{selectedCharacter.background_story}</p>
                </div>
                
                <div>
                  <h4 className="font-semibold mb-2">Personality Traits</h4>
                  <div className="flex flex-wrap gap-2">
                    {selectedCharacter.personality_traits?.map((trait, index) => (
                      <Badge key={index} variant="outline" className="border-white/30 text-white">
                        {trait}
                      </Badge>
                    ))}
                  </div>
                </div>

                <div>
                  <h4 className="font-semibold mb-2">Goals</h4>
                  <ul className="space-y-1">
                    {selectedCharacter.goals?.map((goal, index) => (
                      <li key={index} className="text-sm text-blue-100 flex items-center">
                        <span className="w-2 h-2 bg-yellow-400 rounded-full mr-2"></span>
                        {goal}
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="pt-4">
                  <Button 
                    onClick={() => {
                      startNewStory(selectedCharacter.id)
                      setSelectedCharacter(null)
                    }}
                    className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 w-full"
                  >
                    <Play className="h-4 w-4 mr-2" />
                    Start New Adventure
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </div>
  )
}

export default Dashboard


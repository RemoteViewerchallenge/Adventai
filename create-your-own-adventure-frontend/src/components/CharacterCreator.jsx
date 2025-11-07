import { useState } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Label } from '@/components/ui/label.jsx'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select.jsx'
import { Textarea } from '@/components/ui/textarea.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Loader2, ArrowLeft, Sparkles, User, Palette, Briefcase } from 'lucide-react'

const CharacterCreator = ({ user, onBack, onCharacterCreated }) => {
  const [formData, setFormData] = useState({
    name: '',
    perspective: '1st_person',
    gender: 'male',
    age: 25,
    career: 'ceo',
    image_style: 'realistic'
  })
  const [isCreating, setIsCreating] = useState(false)
  const [createdCharacter, setCreatedCharacter] = useState(null)
  const [error, setError] = useState('')

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const createCharacter = async () => {
    setIsCreating(true)
    setError('')

    try {
      const response = await fetch('/api/characters', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...formData,
          user_id: user.id
        })
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || 'Failed to create character')
      }

      const character = await response.json()
      setCreatedCharacter(character)
    } catch (err) {
      setError(err.message)
    } finally {
      setIsCreating(false)
    }
  }

  const regenerateAvatar = async () => {
    if (!createdCharacter) return

    setIsCreating(true)
    try {
      const response = await fetch(`/api/characters/${createdCharacter.id}/regenerate-avatar`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          style: formData.image_style,
          scene_description: 'portrait style character image'
        })
      })

      if (!response.ok) {
        throw new Error('Failed to regenerate avatar')
      }

      const result = await response.json()
      setCreatedCharacter(prev => ({
        ...prev,
        avatar_url: result.avatar_url
      }))
    } catch (err) {
      setError(err.message)
    } finally {
      setIsCreating(false)
    }
  }

  if (createdCharacter) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 p-4">
        <div className="container mx-auto max-w-4xl">
          <Button 
            variant="ghost" 
            className="text-white mb-6"
            onClick={onBack}
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Home
          </Button>

          <Card className="bg-white/10 border-white/20 text-white">
            <CardHeader className="text-center">
              <CardTitle className="text-3xl flex items-center justify-center">
                <Sparkles className="h-8 w-8 mr-3 text-yellow-400" />
                Character Created Successfully!
              </CardTitle>
              <CardDescription className="text-blue-200">
                Your AI-powered character is ready for adventure
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="grid md:grid-cols-2 gap-6">
                {/* Character Avatar */}
                <div className="text-center">
                  <div className="bg-white/5 rounded-lg p-4 mb-4">
                    {createdCharacter.avatar_url ? (
                      <img 
                        src={createdCharacter.avatar_url} 
                        alt={createdCharacter.name}
                        className="w-64 h-64 object-cover rounded-lg mx-auto"
                      />
                    ) : (
                      <div className="w-64 h-64 bg-gray-600 rounded-lg mx-auto flex items-center justify-center">
                        <User className="h-24 w-24 text-gray-400" />
                      </div>
                    )}
                  </div>
                  <Button 
                    onClick={regenerateAvatar}
                    disabled={isCreating}
                    variant="outline"
                    className="border-white/30 text-white hover:bg-white/10"
                  >
                    {isCreating ? (
                      <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    ) : (
                      <Palette className="h-4 w-4 mr-2" />
                    )}
                    Regenerate Avatar
                  </Button>
                </div>

                {/* Character Details */}
                <div className="space-y-4">
                  <div>
                    <h3 className="text-2xl font-bold">{createdCharacter.name}</h3>
                    <p className="text-blue-200">{createdCharacter.age} year old {createdCharacter.gender}</p>
                  </div>

                  <div className="space-y-2">
                    <Label className="text-white">Career</Label>
                    <Badge variant="secondary" className="bg-blue-600">
                      <Briefcase className="h-3 w-3 mr-1" />
                      {createdCharacter.career.replace('_', ' ').toUpperCase()}
                    </Badge>
                  </div>

                  <div className="space-y-2">
                    <Label className="text-white">Personality Traits</Label>
                    <div className="flex flex-wrap gap-2">
                      {createdCharacter.personality_traits?.map((trait, index) => (
                        <Badge key={index} variant="outline" className="border-white/30 text-white">
                          {trait}
                        </Badge>
                      ))}
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label className="text-white">Background</Label>
                    <p className="text-blue-100 text-sm bg-white/5 p-3 rounded">
                      {createdCharacter.background_story}
                    </p>
                  </div>

                  <div className="space-y-2">
                    <Label className="text-white">Goals</Label>
                    <div className="space-y-1">
                      {createdCharacter.goals?.map((goal, index) => (
                        <div key={index} className="text-sm text-blue-100 flex items-center">
                          <span className="w-2 h-2 bg-yellow-400 rounded-full mr-2"></span>
                          {goal}
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>

              {error && (
                <div className="bg-red-500/20 border border-red-500/50 rounded p-3 text-red-200">
                  {error}
                </div>
              )}

              <div className="flex justify-center space-x-4 pt-6">
                <Button 
                  onClick={onCharacterCreated}
                  className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
                >
                  <Sparkles className="h-4 w-4 mr-2" />
                  Start Adventure
                </Button>
                <Button 
                  variant="outline"
                  className="border-white/30 text-white hover:bg-white/10"
                  onClick={() => {
                    setCreatedCharacter(null)
                    setFormData({
                      name: '',
                      perspective: '1st_person',
                      gender: 'male',
                      age: 25,
                      career: 'ceo',
                      image_style: 'realistic'
                    })
                  }}
                >
                  Create Another Character
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 p-4">
      <div className="container mx-auto max-w-2xl">
        <Button 
          variant="ghost" 
          className="text-white mb-6"
          onClick={onBack}
        >
          <ArrowLeft className="h-4 w-4 mr-2" />
          Back to Home
        </Button>

        <Card className="bg-white/10 border-white/20 text-white">
          <CardHeader className="text-center">
            <CardTitle className="text-3xl flex items-center justify-center">
              <User className="h-8 w-8 mr-3 text-blue-400" />
              Create Your Character
            </CardTitle>
            <CardDescription className="text-blue-200">
              Design your protagonist with AI-powered personality and visual generation
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="grid md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="name" className="text-white">Character Name</Label>
                <Input
                  id="name"
                  placeholder="Enter character name (optional)"
                  value={formData.name}
                  onChange={(e) => handleInputChange('name', e.target.value)}
                  className="bg-white/10 border-white/20 text-white placeholder:text-white/50"
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="age" className="text-white">Age</Label>
                <Input
                  id="age"
                  type="number"
                  min="18"
                  max="80"
                  value={formData.age}
                  onChange={(e) => handleInputChange('age', parseInt(e.target.value))}
                  className="bg-white/10 border-white/20 text-white"
                />
              </div>
            </div>

            <div className="grid md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label className="text-white">Perspective</Label>
                <Select value={formData.perspective} onValueChange={(value) => handleInputChange('perspective', value)}>
                  <SelectTrigger className="bg-white/10 border-white/20 text-white">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="1st_person">First Person (I/me)</SelectItem>
                    <SelectItem value="3rd_person">Third Person (he/she)</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label className="text-white">Gender</Label>
                <Select value={formData.gender} onValueChange={(value) => handleInputChange('gender', value)}>
                  <SelectTrigger className="bg-white/10 border-white/20 text-white">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="male">Male</SelectItem>
                    <SelectItem value="female">Female</SelectItem>
                    <SelectItem value="non-binary">Non-binary</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div className="grid md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label className="text-white">Career/Background</Label>
                <Select value={formData.career} onValueChange={(value) => handleInputChange('career', value)}>
                  <SelectTrigger className="bg-white/10 border-white/20 text-white">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="ceo">CEO/Executive</SelectItem>
                    <SelectItem value="hip_hop_artist">Hip Hop Artist</SelectItem>
                    <SelectItem value="unemployed">Unemployed</SelectItem>
                    <SelectItem value="scientist">Scientist</SelectItem>
                    <SelectItem value="teacher">Teacher</SelectItem>
                    <SelectItem value="artist">Artist</SelectItem>
                    <SelectItem value="detective">Detective</SelectItem>
                    <SelectItem value="soldier">Soldier</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label className="text-white">Visual Style</Label>
                <Select value={formData.image_style} onValueChange={(value) => handleInputChange('image_style', value)}>
                  <SelectTrigger className="bg-white/10 border-white/20 text-white">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="realistic">Realistic</SelectItem>
                    <SelectItem value="anime">Anime</SelectItem>
                    <SelectItem value="fantasy">Fantasy Art</SelectItem>
                    <SelectItem value="cyberpunk">Cyberpunk</SelectItem>
                    <SelectItem value="steampunk">Steampunk</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            {error && (
              <div className="bg-red-500/20 border border-red-500/50 rounded p-3 text-red-200">
                {error}
              </div>
            )}

            <div className="text-center pt-6">
              <Button 
                onClick={createCharacter}
                disabled={isCreating}
                size="lg"
                className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
              >
                {isCreating ? (
                  <>
                    <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                    Creating Character...
                  </>
                ) : (
                  <>
                    <Sparkles className="h-5 w-5 mr-2" />
                    Create Character
                  </>
                )}
              </Button>
              
              <p className="text-sm text-blue-300 mt-3">
                AI will generate personality traits, background story, and visual avatar
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default CharacterCreator


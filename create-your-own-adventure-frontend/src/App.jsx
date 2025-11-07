import { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Sparkles, Users, BookOpen, Mic, Image, Zap } from 'lucide-react'
import CharacterCreator from './components/CharacterCreator.jsx'
import StoryInterface from './components/StoryInterface.jsx'
import Dashboard from './components/Dashboard.jsx'
import './App.css'

function App() {
  const [currentView, setCurrentView] = useState('home')
  const [user, setUser] = useState({ id: 'demo_user_123', name: 'Demo User' })
  const [apiStatus, setApiStatus] = useState(null)

  useEffect(() => {
    // Check API status on load
    checkApiStatus()
  }, [])

  const checkApiStatus = async () => {
    try {
      const response = await fetch('/api/status')
      const data = await response.json()
      setApiStatus(data)
    } catch (error) {
      console.error('Failed to check API status:', error)
      setApiStatus({ status: 'error', message: 'API unavailable' })
    }
  }

  const HomePage = () => (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="flex items-center justify-center mb-4">
            <Sparkles className="h-12 w-12 text-yellow-400 mr-3" />
            <h1 className="text-5xl font-bold text-white">Create Your Own Adventure</h1>
          </div>
          <p className="text-xl text-blue-200 max-w-3xl mx-auto">
            Experience the future of interactive storytelling with AI-powered narratives, 
            dynamic visuals, and immersive voice acting that adapts to your every choice.
          </p>
          
          {/* API Status */}
          {apiStatus && (
            <div className="mt-4">
              <Badge variant={apiStatus.status === 'running' ? 'default' : 'destructive'}>
                API Status: {apiStatus.status}
              </Badge>
            </div>
          )}
        </div>

        {/* Features Grid */}
        <div className="grid md:grid-cols-3 gap-6 mb-12">
          <Card className="bg-white/10 border-white/20 text-white">
            <CardHeader>
              <CardTitle className="flex items-center">
                <BookOpen className="h-6 w-6 mr-2 text-blue-400" />
                Dynamic Narratives
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-blue-100">
                Powered by Mixtral 8x7B, our AI creates rich, branching storylines that 
                respond intelligently to your choices while maintaining character consistency.
              </p>
            </CardContent>
          </Card>

          <Card className="bg-white/10 border-white/20 text-white">
            <CardHeader>
              <CardTitle className="flex items-center">
                <Image className="h-6 w-6 mr-2 text-green-400" />
                Visual Storytelling
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-blue-100">
                Stable Diffusion generates stunning, consistent visuals for every scene, 
                bringing your adventure to life with cinematic imagery.
              </p>
            </CardContent>
          </Card>

          <Card className="bg-white/10 border-white/20 text-white">
            <CardHeader>
              <CardTitle className="flex items-center">
                <Mic className="h-6 w-6 mr-2 text-purple-400" />
                Voice Acting
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-blue-100">
                ElevenLabs provides character-specific voices with emotional depth, 
                creating an immersive audio experience for every story moment.
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Action Buttons */}
        <div className="text-center space-y-4">
          <div className="space-x-4">
            <Button 
              size="lg" 
              className="bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700"
              onClick={() => setCurrentView('character')}
            >
              <Users className="h-5 w-5 mr-2" />
              Create Character
            </Button>
            <Button 
              size="lg" 
              variant="outline" 
              className="border-white/30 text-white hover:bg-white/10"
              onClick={() => setCurrentView('dashboard')}
            >
              <Zap className="h-5 w-5 mr-2" />
              View Dashboard
            </Button>
          </div>
          
          <div className="text-sm text-blue-300">
            <p>✨ Powered by cutting-edge AI technology</p>
            <p>🎭 Unlimited character possibilities</p>
            <p>🌟 Infinite story variations</p>
          </div>
        </div>

        {/* Technology Stack */}
        <div className="mt-16 text-center">
          <h2 className="text-2xl font-bold text-white mb-6">Powered by Advanced AI</h2>
          <div className="grid md:grid-cols-3 gap-4 max-w-2xl mx-auto">
            <div className="bg-white/5 rounded-lg p-4">
              <h3 className="font-semibold text-white">Mixtral 8x7B</h3>
              <p className="text-sm text-blue-200">Narrative Generation</p>
            </div>
            <div className="bg-white/5 rounded-lg p-4">
              <h3 className="font-semibold text-white">Stable Diffusion XL</h3>
              <p className="text-sm text-blue-200">Visual Content</p>
            </div>
            <div className="bg-white/5 rounded-lg p-4">
              <h3 className="font-semibold text-white">ElevenLabs</h3>
              <p className="text-sm text-blue-200">Voice Synthesis</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )

  return (
    <div className="App">
      {currentView === 'home' && <HomePage />}
      {currentView === 'character' && (
        <CharacterCreator 
          user={user} 
          onBack={() => setCurrentView('home')}
          onCharacterCreated={() => setCurrentView('dashboard')}
        />
      )}
      {currentView === 'story' && (
        <StoryInterface 
          user={user} 
          onBack={() => setCurrentView('dashboard')}
        />
      )}
      {currentView === 'dashboard' && (
        <Dashboard 
          user={user} 
          onBack={() => setCurrentView('home')}
          onStartStory={() => setCurrentView('story')}
          onCreateCharacter={() => setCurrentView('character')}
        />
      )}
    </div>
  )
}

export default App


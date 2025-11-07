"""
RunPod AI Services Integration for Create Your Own Adventure
Optimized for RunPod CPU and GPU infrastructure
"""

import os
import requests
import base64
import json
import time
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import asyncio
import aiohttp

logger = logging.getLogger(__name__)

@dataclass
class RunPodEndpoint:
    """RunPod endpoint configuration"""
    endpoint_id: str
    api_key: str
    endpoint_url: str
    model_type: str

class RunPodAIServiceManager:
    """Manages AI services on RunPod infrastructure"""
    
    def __init__(self, runpod_api_key: str, elevenlabs_key: str = ""):
        self.runpod_api_key = runpod_api_key
        self.elevenlabs_key = elevenlabs_key
        self.endpoints = {}
        self.session = None
        
        # Initialize endpoints from environment
        self._initialize_endpoints()
    
    def _initialize_endpoints(self):
        """Initialize RunPod endpoints from environment variables"""
        # Mixtral endpoint
        mixtral_endpoint_id = os.getenv('RUNPOD_MIXTRAL_ENDPOINT_ID')
        if mixtral_endpoint_id:
            self.endpoints['mixtral'] = RunPodEndpoint(
                endpoint_id=mixtral_endpoint_id,
                api_key=self.runpod_api_key,
                endpoint_url=f"https://api.runpod.ai/v2/{mixtral_endpoint_id}/runsync",
                model_type="mixtral"
            )
        
        # Stable Diffusion endpoint
        sdxl_endpoint_id = os.getenv('RUNPOD_SDXL_ENDPOINT_ID')
        if sdxl_endpoint_id:
            self.endpoints['stable_diffusion'] = RunPodEndpoint(
                endpoint_id=sdxl_endpoint_id,
                api_key=self.runpod_api_key,
                endpoint_url=f"https://api.runpod.ai/v2/{sdxl_endpoint_id}/runsync",
                model_type="stable_diffusion"
            )
        
        # Custom pod endpoints (if using dedicated pods instead of serverless)
        mixtral_pod_url = os.getenv('RUNPOD_MIXTRAL_POD_URL')
        if mixtral_pod_url:
            self.endpoints['mixtral_pod'] = RunPodEndpoint(
                endpoint_id="pod",
                api_key="",
                endpoint_url=f"{mixtral_pod_url}/generate",
                model_type="mixtral"
            )
        
        sdxl_pod_url = os.getenv('RUNPOD_SDXL_POD_URL')
        if sdxl_pod_url:
            self.endpoints['sdxl_pod'] = RunPodEndpoint(
                endpoint_id="pod",
                api_key="",
                endpoint_url=f"{sdxl_pod_url}/generate",
                model_type="stable_diffusion"
            )
    
    async def _get_session(self):
        """Get or create aiohttp session"""
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def close_session(self):
        """Close aiohttp session"""
        if self.session:
            await self.session.close()
            self.session = None
    
    async def generate_text_async(self, prompt: str, character_context: Dict, 
                                story_context: List[str], max_length: int = 500,
                                temperature: float = 0.8) -> Dict[str, Any]:
        """Generate text using Mixtral on RunPod (async)"""
        try:
            # Prepare the request payload
            payload = {
                "input": {
                    "prompt": prompt,
                    "character_context": character_context,
                    "story_context": story_context,
                    "max_length": max_length,
                    "temperature": temperature,
                    "top_p": 0.9,
                    "do_sample": True
                }
            }
            
            # Try serverless endpoint first, then pod endpoint
            endpoint_key = 'mixtral' if 'mixtral' in self.endpoints else 'mixtral_pod'
            if endpoint_key not in self.endpoints:
                raise Exception("No Mixtral endpoint configured")
            
            endpoint = self.endpoints[endpoint_key]
            headers = {
                "Content-Type": "application/json"
            }
            
            if endpoint.api_key:
                headers["Authorization"] = f"Bearer {endpoint.api_key}"
            
            session = await self._get_session()
            start_time = time.time()
            
            async with session.post(
                endpoint.endpoint_url,
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=120)
            ) as response:
                
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"RunPod API error: {response.status} - {error_text}")
                
                result = await response.json()
                generation_time = time.time() - start_time
                
                # Handle serverless response format
                if 'output' in result:
                    generated_text = result['output'].get('text', '')
                elif 'text' in result:
                    generated_text = result['text']
                else:
                    raise Exception(f"Unexpected response format: {result}")
                
                return {
                    'text': generated_text,
                    'generation_time': generation_time,
                    'model': 'Mixtral-8x7B-RunPod',
                    'parameters': {
                        'temperature': temperature,
                        'max_length': max_length
                    }
                }
                
        except Exception as e:
            logger.error(f"Text generation failed: {e}")
            raise
    
    def generate_text(self, prompt: str, character_context: Dict, 
                     story_context: List[str], **kwargs) -> Dict[str, Any]:
        """Generate text using Mixtral on RunPod (sync wrapper)"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(
                self.generate_text_async(prompt, character_context, story_context, **kwargs)
            )
        finally:
            loop.close()
    
    async def generate_image_async(self, prompt: str, character_context: Dict = None,
                                 style: str = "realistic", width: int = 1024, 
                                 height: int = 1024, num_images: int = 1) -> Dict[str, Any]:
        """Generate image using Stable Diffusion XL on RunPod (async)"""
        try:
            # Format prompt with character context and style
            formatted_prompt = self._format_image_prompt(prompt, character_context, style)
            
            payload = {
                "input": {
                    "prompt": formatted_prompt,
                    "negative_prompt": "blurry, low quality, distorted, deformed, ugly, bad anatomy",
                    "width": width,
                    "height": height,
                    "num_inference_steps": 30,
                    "guidance_scale": 7.5,
                    "num_images": num_images,
                    "scheduler": "DPMSolverMultistepScheduler"
                }
            }
            
            # Try serverless endpoint first, then pod endpoint
            endpoint_key = 'stable_diffusion' if 'stable_diffusion' in self.endpoints else 'sdxl_pod'
            if endpoint_key not in self.endpoints:
                raise Exception("No Stable Diffusion endpoint configured")
            
            endpoint = self.endpoints[endpoint_key]
            headers = {
                "Content-Type": "application/json"
            }
            
            if endpoint.api_key:
                headers["Authorization"] = f"Bearer {endpoint.api_key}"
            
            session = await self._get_session()
            start_time = time.time()
            
            async with session.post(
                endpoint.endpoint_url,
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=180)
            ) as response:
                
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"RunPod API error: {response.status} - {error_text}")
                
                result = await response.json()
                generation_time = time.time() - start_time
                
                # Handle serverless response format
                if 'output' in result:
                    images = result['output'].get('images', [])
                elif 'images' in result:
                    images = result['images']
                else:
                    raise Exception(f"Unexpected response format: {result}")
                
                if not images:
                    raise Exception("No images generated")
                
                return {
                    'image_data': images[0],  # Return first image as base64
                    'images': images,  # All images
                    'generation_time': generation_time,
                    'model': 'Stable-Diffusion-XL-RunPod',
                    'prompt': formatted_prompt,
                    'parameters': {
                        'width': width,
                        'height': height,
                        'style': style
                    }
                }
                
        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            raise
    
    def generate_image(self, prompt: str, character_context: Dict = None, **kwargs) -> Dict[str, Any]:
        """Generate image using Stable Diffusion XL on RunPod (sync wrapper)"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(
                self.generate_image_async(prompt, character_context, **kwargs)
            )
        finally:
            loop.close()
    
    def _format_image_prompt(self, prompt: str, character_context: Dict = None, 
                           style: str = "realistic") -> str:
        """Format image prompt with character context and style"""
        prompt_parts = [prompt]
        
        # Add character context if provided
        if character_context:
            if character_context.get('visual_description'):
                prompt_parts.append(character_context['visual_description'])
            
            # Add character-specific details
            if character_context.get('gender'):
                prompt_parts.append(f"{character_context['gender']} character")
            if character_context.get('age'):
                age_desc = "young" if character_context['age'] < 25 else "middle-aged" if character_context['age'] < 45 else "mature"
                prompt_parts.append(f"{age_desc} person")
        
        # Add style modifiers
        style_modifiers = {
            "realistic": "photorealistic, highly detailed, professional photography, 8k resolution",
            "anime": "anime style, manga art, cel shading, vibrant colors",
            "fantasy": "fantasy art, magical, ethereal, detailed illustration, concept art",
            "cyberpunk": "cyberpunk style, neon lights, futuristic, sci-fi, digital art",
            "steampunk": "steampunk aesthetic, Victorian era, brass and copper, mechanical, vintage"
        }
        
        if style in style_modifiers:
            prompt_parts.append(style_modifiers[style])
        
        # Add quality modifiers
        prompt_parts.append("high quality, detailed, masterpiece, best quality")
        
        return ", ".join(prompt_parts)
    
    async def synthesize_speech_async(self, text: str, character_context: Dict = None,
                                    emotion: str = "neutral") -> Dict[str, Any]:
        """Synthesize speech using ElevenLabs (async)"""
        if not self.elevenlabs_key:
            raise Exception("ElevenLabs API key not configured")
        
        try:
            # Select voice based on character context
            voice_id = self._select_voice(character_context)
            
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
            
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.elevenlabs_key
            }
            
            # Configure voice settings based on emotion
            voice_settings = self._get_voice_settings(emotion)
            
            payload = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": voice_settings
            }
            
            session = await self._get_session()
            start_time = time.time()
            
            async with session.post(
                url,
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"ElevenLabs API error: {response.status} - {error_text}")
                
                audio_data = await response.read()
                generation_time = time.time() - start_time
                
                # Convert to base64 for storage/transmission
                audio_base64 = base64.b64encode(audio_data).decode('utf-8')
                
                return {
                    'audio_data': audio_base64,
                    'generation_time': generation_time,
                    'model': 'ElevenLabs',
                    'voice_id': voice_id,
                    'text': text,
                    'emotion': emotion
                }
                
        except Exception as e:
            logger.error(f"Speech synthesis failed: {e}")
            raise
    
    def synthesize_speech(self, text: str, character_context: Dict = None, **kwargs) -> Dict[str, Any]:
        """Synthesize speech using ElevenLabs (sync wrapper)"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(
                self.synthesize_speech_async(text, character_context, **kwargs)
            )
        finally:
            loop.close()
    
    def _select_voice(self, character_context: Dict = None) -> str:
        """Select appropriate voice based on character context"""
        if not character_context:
            return "21m00Tcm4TlvDq8ikWAM"  # Default voice
        
        gender = character_context.get('gender', 'male')
        age = character_context.get('age', 30)
        
        # Voice mapping based on character attributes
        voice_map = {
            ('male', 'young'): "21m00Tcm4TlvDq8ikWAM",      # Rachel (young male)
            ('male', 'middle'): "29vD33N1CtxCmqQRPOHJ",     # Drew (middle-aged male)
            ('male', 'mature'): "2EiwWnXFnvU5JabPnv8n",     # Clyde (mature male)
            ('female', 'young'): "EXAVITQu4vr4xnSDxMaL",    # Bella (young female)
            ('female', 'middle'): "MF3mGyEYCl7XYWbV9V6O",   # Elli (middle-aged female)
            ('female', 'mature'): "oWAxZDx7w5VEj9dCyTzz",   # Grace (mature female)
        }
        
        age_category = 'young' if age < 30 else 'middle' if age < 50 else 'mature'
        voice_key = (gender, age_category)
        
        return voice_map.get(voice_key, "21m00Tcm4TlvDq8ikWAM")
    
    def _get_voice_settings(self, emotion: str) -> Dict[str, float]:
        """Get voice settings based on emotion"""
        emotion_settings = {
            'neutral': {'stability': 0.5, 'similarity_boost': 0.5},
            'happy': {'stability': 0.3, 'similarity_boost': 0.7},
            'sad': {'stability': 0.7, 'similarity_boost': 0.3},
            'angry': {'stability': 0.2, 'similarity_boost': 0.8},
            'excited': {'stability': 0.1, 'similarity_boost': 0.9},
            'calm': {'stability': 0.8, 'similarity_boost': 0.4}
        }
        
        return emotion_settings.get(emotion, emotion_settings['neutral'])
    
    async def generate_story_segment_async(self, user_input: str, character_context: Dict,
                                         story_context: List[str], content_preferences: Dict) -> Dict[str, Any]:
        """Generate complete story segment with text, image, and audio (async)"""
        try:
            # Generate narrative text
            narrative_result = await self.generate_text_async(
                user_input, character_context, story_context
            )
            
            results = {
                'narrative': narrative_result,
                'generation_time': narrative_result['generation_time']
            }
            
            # Generate image if enabled
            if content_preferences.get('generate_images', True):
                try:
                    image_result = await self.generate_image_async(
                        narrative_result['text'][:200],  # Use first part of narrative
                        character_context,
                        style=content_preferences.get('image_style', 'realistic')
                    )
                    results['image'] = image_result
                    results['generation_time'] += image_result['generation_time']
                except Exception as e:
                    logger.warning(f"Image generation failed: {e}")
            
            # Generate audio if enabled
            if content_preferences.get('generate_audio', True):
                try:
                    audio_result = await self.synthesize_speech_async(
                        narrative_result['text'],
                        character_context,
                        emotion=content_preferences.get('emotion', 'neutral')
                    )
                    results['audio'] = audio_result
                    results['generation_time'] += audio_result['generation_time']
                except Exception as e:
                    logger.warning(f"Audio generation failed: {e}")
            
            return results
            
        except Exception as e:
            logger.error(f"Story segment generation failed: {e}")
            raise
    
    def generate_story_segment(self, user_input: str, character_context: Dict,
                             story_context: List[str], content_preferences: Dict) -> Dict[str, Any]:
        """Generate complete story segment with text, image, and audio (sync wrapper)"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(
                self.generate_story_segment_async(user_input, character_context, story_context, content_preferences)
            )
        finally:
            loop.close()
    
    def health_check(self) -> Dict[str, Any]:
        """Check health of all configured endpoints"""
        health_status = {
            'timestamp': time.time(),
            'endpoints': {},
            'overall_status': 'healthy'
        }
        
        for name, endpoint in self.endpoints.items():
            try:
                # Simple health check - attempt to connect
                response = requests.get(
                    endpoint.endpoint_url.replace('/runsync', '/health').replace('/generate', '/health'),
                    timeout=10
                )
                
                if response.status_code == 200:
                    health_status['endpoints'][name] = 'healthy'
                else:
                    health_status['endpoints'][name] = f'unhealthy ({response.status_code})'
                    health_status['overall_status'] = 'degraded'
                    
            except Exception as e:
                health_status['endpoints'][name] = f'error ({str(e)})'
                health_status['overall_status'] = 'degraded'
        
        return health_status

# Compatibility wrapper for existing code
class AIServiceManager(RunPodAIServiceManager):
    """Compatibility wrapper for existing AIServiceManager"""
    
    def __init__(self, huggingface_key: str = "", elevenlabs_key: str = ""):
        # Use RunPod API key from environment
        runpod_key = os.getenv('RUNPOD_API_KEY', '')
        super().__init__(runpod_key, elevenlabs_key)
        
        # Create compatibility attributes
        self.mixtral = self
        self.stable_diffusion = self
        self.elevenlabs = self
    
    def generate_narrative(self, prompt: str, character_context: Dict, story_context: List[str]) -> Dict[str, Any]:
        """Compatibility method for narrative generation"""
        return self.generate_text(prompt, character_context, story_context)
    
    def generate_character_image(self, character_context: Dict, scene_description: str = "", style: str = "realistic") -> Dict[str, Any]:
        """Compatibility method for character image generation"""
        prompt = f"Character portrait: {character_context.get('visual_description', '')}"
        if scene_description:
            prompt += f", {scene_description}"
        
        return self.generate_image(prompt, character_context, style=style)
    
    def generate_scene_image(self, scene_description: str, character_context: Dict, style: str = "realistic") -> Dict[str, Any]:
        """Compatibility method for scene image generation"""
        return self.generate_image(scene_description, character_context, style=style)

# Error classes
class AIServiceError(Exception):
    """Base exception for AI service errors"""
    pass

class RunPodError(AIServiceError):
    """RunPod-specific errors"""
    pass


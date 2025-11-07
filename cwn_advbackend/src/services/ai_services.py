import os
import requests
import json
import time
import base64
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class AIServiceError(Exception):
    """Custom exception for AI service errors"""
    pass

class MixtralService:
    """Service for interacting with Mixtral 8x7B for narrative generation"""
    
    def __init__(self, api_key: str, base_url: str = None):
        self.api_key = api_key
        self.base_url = base_url or "https://api-inference.huggingface.co/models/mistralai/Mixtral-8x7B-Instruct-v0.1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def generate_narrative(self, prompt: str, character_context: Dict, story_context: List, 
                          max_length: int = 500, temperature: float = 0.8) -> Dict:
        """Generate narrative text using Mixtral 8x7B"""
        try:
            # Construct comprehensive prompt with context
            full_prompt = self._build_narrative_prompt(prompt, character_context, story_context)
            
            payload = {
                "inputs": full_prompt,
                "parameters": {
                    "max_new_tokens": max_length,
                    "temperature": temperature,
                    "top_p": 0.9,
                    "do_sample": True,
                    "return_full_text": False
                }
            }
            
            start_time = time.time()
            response = requests.post(self.base_url, headers=self.headers, json=payload)
            generation_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    generated_text = result[0].get('generated_text', '')
                    return {
                        'text': generated_text.strip(),
                        'generation_time': generation_time,
                        'model': 'Mixtral-8x7B-Instruct',
                        'parameters': payload['parameters']
                    }
                else:
                    raise AIServiceError("Invalid response format from Mixtral API")
            else:
                raise AIServiceError(f"Mixtral API error: {response.status_code} - {response.text}")
                
        except requests.RequestException as e:
            raise AIServiceError(f"Network error calling Mixtral API: {str(e)}")
        except Exception as e:
            raise AIServiceError(f"Unexpected error in narrative generation: {str(e)}")
    
    def _build_narrative_prompt(self, user_input: str, character_context: Dict, story_context: List) -> str:
        """Build comprehensive prompt for narrative generation"""
        prompt_parts = []
        
        # System instruction
        prompt_parts.append("[INST] You are a creative storyteller generating immersive interactive fiction.")
        prompt_parts.append("Generate 1-4 paragraphs of engaging narrative that:")
        prompt_parts.append("- Responds to the user's choice/action")
        prompt_parts.append("- Maintains character consistency")
        prompt_parts.append("- Advances the plot meaningfully")
        prompt_parts.append("- Ends with an open situation for the next choice")
        prompt_parts.append("- Uses vivid, descriptive language")
        
        # Character context
        if character_context:
            prompt_parts.append(f"\nCHARACTER: {character_context.get('name', 'The protagonist')}")
            prompt_parts.append(f"Perspective: {character_context.get('perspective', '1st person')}")
            prompt_parts.append(f"Background: {character_context.get('background_story', '')}")
            
            traits = character_context.get('personality_traits', [])
            if traits:
                prompt_parts.append(f"Personality: {', '.join(traits)}")
        
        # Story context (recent events)
        if story_context:
            prompt_parts.append("\nRECENT STORY EVENTS:")
            for i, context_item in enumerate(story_context[-5:]):  # Last 5 events
                prompt_parts.append(f"{i+1}. {context_item}")
        
        # User input
        prompt_parts.append(f"\nUSER ACTION/CHOICE: {user_input}")
        prompt_parts.append("\nGenerate the next narrative segment: [/INST]")
        
        return "\n".join(prompt_parts)
    
    def generate_character_dialogue(self, character_context: Dict, situation: str, 
                                  emotion: str = "neutral") -> Dict:
        """Generate character-specific dialogue"""
        try:
            prompt = self._build_dialogue_prompt(character_context, situation, emotion)
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 200,
                    "temperature": 0.9,
                    "top_p": 0.95,
                    "do_sample": True,
                    "return_full_text": False
                }
            }
            
            start_time = time.time()
            response = requests.post(self.base_url, headers=self.headers, json=payload)
            generation_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    dialogue = result[0].get('generated_text', '').strip()
                    return {
                        'dialogue': dialogue,
                        'generation_time': generation_time,
                        'emotion': emotion,
                        'character': character_context.get('name', 'Character')
                    }
            
            raise AIServiceError("Failed to generate character dialogue")
            
        except Exception as e:
            raise AIServiceError(f"Error generating dialogue: {str(e)}")
    
    def _build_dialogue_prompt(self, character_context: Dict, situation: str, emotion: str) -> str:
        """Build prompt for character dialogue generation"""
        prompt_parts = []
        
        prompt_parts.append("[INST] Generate character dialogue for this situation.")
        prompt_parts.append(f"Character: {character_context.get('name', 'Character')}")
        prompt_parts.append(f"Personality: {', '.join(character_context.get('personality_traits', []))}")
        prompt_parts.append(f"Background: {character_context.get('background_story', '')}")
        prompt_parts.append(f"Current emotion: {emotion}")
        prompt_parts.append(f"Situation: {situation}")
        prompt_parts.append("Generate natural, character-appropriate dialogue (1-3 sentences): [/INST]")
        
        return "\n".join(prompt_parts)


class StableDiffusionService:
    """Service for generating images using Stable Diffusion"""
    
    def __init__(self, api_key: str, base_url: str = None):
        self.api_key = api_key
        self.base_url = base_url or "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def generate_character_image(self, character_context: Dict, scene_description: str = "",
                               style: str = "realistic") -> Dict:
        """Generate character image with consistent appearance"""
        try:
            prompt = self._build_character_prompt(character_context, scene_description, style)
            negative_prompt = self._get_negative_prompt()
            
            return self._generate_image(prompt, negative_prompt, "character")
            
        except Exception as e:
            raise AIServiceError(f"Error generating character image: {str(e)}")
    
    def generate_scene_image(self, scene_description: str, character_context: Dict = None,
                           style: str = "realistic", mood: str = "neutral") -> Dict:
        """Generate scene/location image"""
        try:
            prompt = self._build_scene_prompt(scene_description, character_context, style, mood)
            negative_prompt = self._get_negative_prompt()
            
            return self._generate_image(prompt, negative_prompt, "scene")
            
        except Exception as e:
            raise AIServiceError(f"Error generating scene image: {str(e)}")
    
    def _generate_image(self, prompt: str, negative_prompt: str, image_type: str) -> Dict:
        """Core image generation method"""
        payload = {
            "inputs": prompt,
            "parameters": {
                "negative_prompt": negative_prompt,
                "num_inference_steps": 30,
                "guidance_scale": 7.5,
                "width": 768,
                "height": 768
            }
        }
        
        start_time = time.time()
        response = requests.post(self.base_url, headers=self.headers, json=payload)
        generation_time = time.time() - start_time
        
        if response.status_code == 200:
            image_data = response.content
            return {
                'image_data': base64.b64encode(image_data).decode('utf-8'),
                'prompt': prompt,
                'generation_time': generation_time,
                'image_type': image_type,
                'model': 'stable-diffusion-xl-base-1.0'
            }
        else:
            raise AIServiceError(f"Stable Diffusion API error: {response.status_code}")
    
    def _build_character_prompt(self, character_context: Dict, scene_description: str, style: str) -> str:
        """Build prompt for character image generation"""
        prompt_parts = []
        
        # Character description
        name = character_context.get('name', 'character')
        gender = character_context.get('gender', 'person')
        age = character_context.get('age', 25)
        
        prompt_parts.append(f"portrait of {name}, {age} year old {gender}")
        
        # Visual description if available
        if character_context.get('visual_description'):
            prompt_parts.append(character_context['visual_description'])
        
        # Career/role context
        career = character_context.get('career', '')
        if career:
            prompt_parts.append(f"{career} profession")
        
        # Scene context
        if scene_description:
            prompt_parts.append(f"in {scene_description}")
        
        # Style modifiers
        style_modifiers = {
            'realistic': 'photorealistic, detailed, high quality',
            'anime': 'anime style, manga style, detailed anime art',
            'fantasy': 'fantasy art, detailed fantasy illustration, magical'
        }
        
        prompt_parts.append(style_modifiers.get(style, style_modifiers['realistic']))
        prompt_parts.append("masterpiece, best quality, detailed")
        
        return ", ".join(prompt_parts)
    
    def _build_scene_prompt(self, scene_description: str, character_context: Dict, style: str, mood: str) -> str:
        """Build prompt for scene image generation"""
        prompt_parts = [scene_description]
        
        # Add character if provided
        if character_context:
            name = character_context.get('name', 'character')
            prompt_parts.append(f"featuring {name}")
        
        # Mood modifiers
        mood_modifiers = {
            'dark': 'dark atmosphere, moody lighting, shadows',
            'bright': 'bright lighting, cheerful atmosphere, vibrant colors',
            'mysterious': 'mysterious atmosphere, fog, dramatic lighting',
            'peaceful': 'peaceful, serene, calm atmosphere',
            'tense': 'tense atmosphere, dramatic, high contrast'
        }
        
        if mood in mood_modifiers:
            prompt_parts.append(mood_modifiers[mood])
        
        # Style modifiers
        style_modifiers = {
            'realistic': 'photorealistic, detailed, cinematic',
            'anime': 'anime background, detailed anime art',
            'fantasy': 'fantasy landscape, magical, detailed fantasy art'
        }
        
        prompt_parts.append(style_modifiers.get(style, style_modifiers['realistic']))
        prompt_parts.append("masterpiece, best quality, detailed")
        
        return ", ".join(prompt_parts)
    
    def _get_negative_prompt(self) -> str:
        """Get negative prompt to avoid unwanted elements"""
        return ("low quality, blurry, distorted, deformed, ugly, bad anatomy, "
                "bad proportions, extra limbs, cloned face, disfigured, "
                "gross proportions, malformed limbs, missing arms, missing legs, "
                "extra arms, extra legs, mutated hands, poorly drawn hands, "
                "poorly drawn face, mutation, deformed, bad art, beginner, "
                "amateur, distorted face")


class ElevenLabsService:
    """Service for text-to-speech using ElevenLabs"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.elevenlabs.io/v1"
        self.headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": api_key
        }
    
    def synthesize_speech(self, text: str, character_context: Dict = None, 
                         emotion: str = "neutral") -> Dict:
        """Convert text to speech with character-appropriate voice"""
        try:
            voice_id = self._select_voice(character_context)
            voice_settings = self._get_voice_settings(emotion)
            
            url = f"{self.base_url}/text-to-speech/{voice_id}"
            
            payload = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": voice_settings
            }
            
            start_time = time.time()
            response = requests.post(url, json=payload, headers=self.headers)
            generation_time = time.time() - start_time
            
            if response.status_code == 200:
                audio_data = response.content
                return {
                    'audio_data': base64.b64encode(audio_data).decode('utf-8'),
                    'voice_id': voice_id,
                    'emotion': emotion,
                    'generation_time': generation_time,
                    'text': text,
                    'character': character_context.get('name', 'Narrator') if character_context else 'Narrator'
                }
            else:
                raise AIServiceError(f"ElevenLabs API error: {response.status_code} - {response.text}")
                
        except requests.RequestException as e:
            raise AIServiceError(f"Network error calling ElevenLabs API: {str(e)}")
        except Exception as e:
            raise AIServiceError(f"Unexpected error in speech synthesis: {str(e)}")
    
    def _select_voice(self, character_context: Dict = None) -> str:
        """Select appropriate voice based on character context"""
        if not character_context:
            return "21m00Tcm4TlvDq8ikWAM"  # Default narrator voice
        
        # Voice selection based on character attributes
        gender = character_context.get('gender', 'neutral')
        age = character_context.get('age', 25)
        personality = character_context.get('personality_traits', [])
        
        # Predefined voice mappings (these would be actual ElevenLabs voice IDs)
        voice_map = {
            'male_young': "21m00Tcm4TlvDq8ikWAM",
            'male_mature': "AZnzlk1XvdvUeBnXmlld",
            'female_young': "EXAVITQu4vr4xnSDxMaL",
            'female_mature': "MF3mGyEYCl7XYWbV9V6O",
            'neutral': "21m00Tcm4TlvDq8ikWAM"
        }
        
        # Simple voice selection logic
        if gender == 'male':
            voice_key = 'male_young' if age < 30 else 'male_mature'
        elif gender == 'female':
            voice_key = 'female_young' if age < 30 else 'female_mature'
        else:
            voice_key = 'neutral'
        
        return voice_map.get(voice_key, voice_map['neutral'])
    
    def _get_voice_settings(self, emotion: str) -> Dict:
        """Get voice settings based on emotion"""
        emotion_settings = {
            'neutral': {"stability": 0.5, "similarity_boost": 0.5},
            'excited': {"stability": 0.3, "similarity_boost": 0.7},
            'sad': {"stability": 0.7, "similarity_boost": 0.3},
            'angry': {"stability": 0.4, "similarity_boost": 0.8},
            'calm': {"stability": 0.8, "similarity_boost": 0.4},
            'mysterious': {"stability": 0.6, "similarity_boost": 0.6}
        }
        
        return emotion_settings.get(emotion, emotion_settings['neutral'])


class AIServiceManager:
    """Orchestrates all AI services for coordinated content generation"""
    
    def __init__(self, huggingface_key: str, elevenlabs_key: str):
        self.mixtral = MixtralService(huggingface_key)
        self.stable_diffusion = StableDiffusionService(huggingface_key)
        self.elevenlabs = ElevenLabsService(elevenlabs_key)
    
    def generate_story_segment(self, user_input: str, character_context: Dict, 
                             story_context: List, generation_settings: Dict = None) -> Dict:
        """Generate complete story segment with text, image, and audio"""
        try:
            settings = generation_settings or {}
            
            # Generate narrative text
            narrative_result = self.mixtral.generate_narrative(
                user_input, character_context, story_context,
                max_length=settings.get('max_length', 500),
                temperature=settings.get('temperature', 0.8)
            )
            
            narrative_text = narrative_result['text']
            
            # Generate scene image
            image_result = None
            if settings.get('generate_image', True):
                try:
                    style = character_context.get('image_style', 'realistic')
                    image_result = self.stable_diffusion.generate_scene_image(
                        narrative_text[:200],  # Use first part of narrative for scene
                        character_context,
                        style=style
                    )
                except Exception as e:
                    logger.warning(f"Image generation failed: {str(e)}")
            
            # Generate audio narration
            audio_result = None
            if settings.get('generate_audio', True):
                try:
                    audio_result = self.elevenlabs.synthesize_speech(
                        narrative_text,
                        character_context
                    )
                except Exception as e:
                    logger.warning(f"Audio generation failed: {str(e)}")
            
            return {
                'narrative': narrative_result,
                'image': image_result,
                'audio': audio_result,
                'generation_time': (
                    narrative_result.get('generation_time', 0) +
                    (image_result.get('generation_time', 0) if image_result else 0) +
                    (audio_result.get('generation_time', 0) if audio_result else 0)
                )
            }
            
        except Exception as e:
            raise AIServiceError(f"Error generating story segment: {str(e)}")
    
    def regenerate_content(self, content_type: str, original_prompt: str, 
                          character_context: Dict, **kwargs) -> Dict:
        """Regenerate specific content type"""
        try:
            if content_type == 'narrative':
                return self.mixtral.generate_narrative(
                    original_prompt, character_context, 
                    kwargs.get('story_context', [])
                )
            elif content_type == 'image':
                return self.stable_diffusion.generate_scene_image(
                    original_prompt, character_context,
                    style=kwargs.get('style', 'realistic')
                )
            elif content_type == 'audio':
                return self.elevenlabs.synthesize_speech(
                    original_prompt, character_context,
                    emotion=kwargs.get('emotion', 'neutral')
                )
            else:
                raise AIServiceError(f"Unknown content type: {content_type}")
                
        except Exception as e:
            raise AIServiceError(f"Error regenerating {content_type}: {str(e)}")


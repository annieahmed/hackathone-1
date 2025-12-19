"""
OpenAI Whisper Speech-to-Text Implementation for Humanoid Robotics

This module implements a speech recognition system using OpenAI Whisper
for humanoid robots to process voice commands.
"""

import os
import asyncio
import threading
from typing import Optional, Dict, Any
import numpy as np
import pyaudio
import wave
import whisper
from pathlib import Path


class WhisperSpeechRecognizer:
    """
    A class to handle speech recognition using OpenAI Whisper model.
    """
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize the Whisper speech recognizer.
        
        Args:
            model_size: Size of the Whisper model ('tiny', 'base', 'small', 'medium', 'large')
        """
        self.model_size = model_size
        self.model = None
        self.audio_format = pyaudio.paInt16
        self.channels = 1
        self.rate = 16000  # Sample rate
        self.chunk = 1024  # Buffer size
        self.recording = False
        self.audio_data = []
        
        # Load the Whisper model
        self._load_model()
    
    def _load_model(self):
        """Load the Whisper model based on the specified size."""
        print(f"Loading Whisper {self.model_size} model...")
        self.model = whisper.load_model(self.model_size)
        print("Whisper model loaded successfully.")
    
    def record_audio(self, duration: int = 5, filename: str = "temp_recording.wav") -> str:
        """
        Record audio for a specified duration.
        
        Args:
            duration: Recording duration in seconds
            filename: Temporary file to save the recording
            
        Returns:
            Path to the recorded audio file
        """
        audio = pyaudio.PyAudio()
        
        # Start recording
        stream = audio.open(
            format=self.audio_format,
            channels=self.channels,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk
        )
        
        print(f"Recording for {duration} seconds...")
        frames = []
        
        for _ in range(0, int(self.rate / self.chunk * duration)):
            data = stream.read(self.chunk)
            frames.append(data)
        
        print("Recording finished.")
        
        # Stop and close the stream
        stream.stop_stream()
        stream.close()
        audio.terminate()
        
        # Save the recorded data as a WAV file
        wf = wave.open(filename, 'wb')
        wf.setnchannels(self.channels)
        wf.setsampwidth(audio.get_sample_size(self.audio_format))
        wf.setframerate(self.rate)
        wf.writeframes(b''.join(frames))
        wf.close()
        
        return filename
    
    def transcribe_audio(self, audio_file: str) -> str:
        """
        Transcribe audio file using Whisper model.
        
        Args:
            audio_file: Path to the audio file to transcribe
            
        Returns:
            Transcribed text
        """
        result = self.model.transcribe(audio_file)
        return result["text"].strip()
    
    def transcribe_from_microphone(self, duration: int = 5) -> str:
        """
        Record from microphone and transcribe in one step.
        
        Args:
            duration: Recording duration in seconds
            
        Returns:
            Transcribed text
        """
        temp_filename = "temp_recording.wav"
        try:
            # Record audio
            self.record_audio(duration, temp_filename)
            
            # Transcribe the recorded audio
            transcription = self.transcribe_audio(temp_filename)
            
            # Clean up temporary file
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
            
            return transcription
        except Exception as e:
            print(f"Error during transcription: {e}")
            
            # Clean up temporary file in case of error
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
            
            return ""


# Example usage
if __name__ == "__main__":
    # Initialize the Whisper speech recognizer
    recognizer = WhisperSpeechRecognizer(model_size="base")
    
    # Example: Transcribe from microphone
    print("Say something...")
    text = recognizer.transcribe_from_microphone(duration=5)
    print(f"You said: {text}")
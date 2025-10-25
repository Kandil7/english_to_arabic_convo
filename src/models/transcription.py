"""Whisper-based audio transcription module."""

import logging
import os
from pathlib import Path
from typing import Optional, Dict, Any

import whisper
import torch

logger = logging.getLogger(__name__)


class WhisperTranscriber:
    """Handles audio transcription using OpenAI's Whisper model."""

    def __init__(
        self,
        model_name: str = "base",
        device: str = "auto",
        language: str = "en"
    ):
        """
        Initialize the Whisper transcriber.

        Args:
            model_name: Whisper model size (tiny, base, small, medium, large, large-v2)
            device: Device to run on ('auto', 'cuda', or 'cpu')
            language: Language code for transcription (default: 'en')

        Raises:
            ValueError: If model_name is invalid
            RuntimeError: If model fails to load
        """
        self.model_name = model_name
        self.language = language

        # Determine device
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        logger.info(f"Initializing Whisper model '{model_name}' on device '{self.device}'")

        try:
            self.model = whisper.load_model(model_name, device=self.device)
            logger.info(f"Whisper model '{model_name}' loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model '{model_name}': {str(e)}")
            raise RuntimeError(f"Failed to load Whisper model: {str(e)}") from e

    def transcribe(
        self,
        audio_path: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Transcribe audio file to text.

        Args:
            audio_path: Path to audio file
            **kwargs: Additional arguments to pass to whisper.transcribe()

        Returns:
            Dictionary containing transcription results with keys:
                - text: Transcribed text
                - segments: List of segments with timestamps
                - language: Detected/specified language

        Raises:
            FileNotFoundError: If audio file doesn't exist
            ValueError: If audio file format is invalid
            RuntimeError: If transcription fails
        """
        # Validate input
        if not audio_path:
            raise ValueError("Audio path cannot be empty")

        audio_file = Path(audio_path)
        if not audio_file.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        if not audio_file.is_file():
            raise ValueError(f"Path is not a file: {audio_path}")

        # Check file extension
        valid_extensions = {'.wav', '.mp3', '.flac', '.m4a', '.ogg'}
        if audio_file.suffix.lower() not in valid_extensions:
            logger.warning(
                f"Audio file has unusual extension '{audio_file.suffix}'. "
                f"Supported: {valid_extensions}"
            )

        logger.info(f"Transcribing audio file: {audio_path}")

        try:
            # Set default language if not in kwargs
            if 'language' not in kwargs:
                kwargs['language'] = self.language

            result = self.model.transcribe(audio_path, **kwargs)

            logger.info(
                f"Transcription completed. Text length: {len(result['text'])} characters"
            )

            return result

        except Exception as e:
            logger.error(f"Transcription failed for '{audio_path}': {str(e)}")
            raise RuntimeError(f"Transcription failed: {str(e)}") from e

    def transcribe_text_only(self, audio_path: str, **kwargs) -> str:
        """
        Transcribe audio and return only the text.

        Args:
            audio_path: Path to audio file
            **kwargs: Additional arguments to pass to whisper.transcribe()

        Returns:
            Transcribed text as string

        Raises:
            FileNotFoundError: If audio file doesn't exist
            RuntimeError: If transcription fails
        """
        result = self.transcribe(audio_path, **kwargs)
        return result["text"]

    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the loaded model.

        Returns:
            Dictionary with model information
        """
        return {
            "model_name": self.model_name,
            "device": self.device,
            "language": self.language,
            "is_cuda_available": torch.cuda.is_available(),
        }

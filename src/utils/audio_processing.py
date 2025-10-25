"""Audio processing utilities for file validation and conversion."""

import logging
import os
from pathlib import Path
from typing import Tuple, Optional

logger = logging.getLogger(__name__)


class AudioProcessor:
    """Handles audio file validation and processing."""

    SUPPORTED_FORMATS = {'.wav', '.mp3', '.flac', '.m4a', '.ogg'}
    DEFAULT_SAMPLE_RATE = 16000
    DEFAULT_CHANNELS = 1

    def __init__(
        self,
        max_duration_seconds: int = 300,
        max_file_size_mb: int = 50,
        sample_rate: int = DEFAULT_SAMPLE_RATE,
        channels: int = DEFAULT_CHANNELS
    ):
        """
        Initialize the audio processor.

        Args:
            max_duration_seconds: Maximum allowed audio duration in seconds
            max_file_size_mb: Maximum allowed file size in megabytes
            sample_rate: Target sample rate for audio processing
            channels: Target number of audio channels (1=mono, 2=stereo)
        """
        self.max_duration_seconds = max_duration_seconds
        self.max_file_size_mb = max_file_size_mb
        self.sample_rate = sample_rate
        self.channels = channels

        logger.info(
            f"AudioProcessor initialized (max_duration={max_duration_seconds}s, "
            f"max_size={max_file_size_mb}MB, sample_rate={sample_rate}Hz, "
            f"channels={channels})"
        )

    def validate_audio_file(self, file_path: str) -> Tuple[bool, Optional[str]]:
        """
        Validate audio file for processing.

        Args:
            file_path: Path to audio file

        Returns:
            Tuple of (is_valid, error_message)
            - is_valid: True if file is valid, False otherwise
            - error_message: Description of error if invalid, None if valid

        Examples:
            >>> processor = AudioProcessor()
            >>> is_valid, error = processor.validate_audio_file("audio.wav")
            >>> if not is_valid:
            ...     print(f"Error: {error}")
        """
        try:
            # Check if path is provided
            if not file_path:
                return False, "Audio file path cannot be empty"

            audio_file = Path(file_path)

            # Check if file exists
            if not audio_file.exists():
                return False, f"Audio file not found: {file_path}"

            # Check if it's a file (not directory)
            if not audio_file.is_file():
                return False, f"Path is not a file: {file_path}"

            # Check file extension
            if audio_file.suffix.lower() not in self.SUPPORTED_FORMATS:
                return False, (
                    f"Unsupported audio format: {audio_file.suffix}. "
                    f"Supported formats: {', '.join(self.SUPPORTED_FORMATS)}"
                )

            # Check file size
            file_size_mb = audio_file.stat().st_size / (1024 * 1024)
            if file_size_mb > self.max_file_size_mb:
                return False, (
                    f"File size ({file_size_mb:.2f}MB) exceeds maximum "
                    f"allowed size ({self.max_file_size_mb}MB)"
                )

            # All checks passed
            logger.info(f"Audio file validation passed: {file_path}")
            return True, None

        except Exception as e:
            error_msg = f"Error validating audio file: {str(e)}"
            logger.error(error_msg)
            return False, error_msg

    def get_audio_info(self, file_path: str) -> dict:
        """
        Get information about an audio file.

        Args:
            file_path: Path to audio file

        Returns:
            Dictionary with audio file information

        Raises:
            FileNotFoundError: If file doesn't exist
        """
        audio_file = Path(file_path)

        if not audio_file.exists():
            raise FileNotFoundError(f"Audio file not found: {file_path}")

        file_size_bytes = audio_file.stat().st_size
        file_size_mb = file_size_bytes / (1024 * 1024)

        return {
            "path": str(audio_file.absolute()),
            "name": audio_file.name,
            "extension": audio_file.suffix,
            "size_bytes": file_size_bytes,
            "size_mb": round(file_size_mb, 2),
            "exists": True,
        }

    @staticmethod
    def is_ffmpeg_available() -> bool:
        """
        Check if FFmpeg is available on the system.

        Returns:
            True if FFmpeg is available, False otherwise
        """
        try:
            import subprocess
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
        except Exception as e:
            logger.warning(f"Error checking FFmpeg availability: {str(e)}")
            return False

    def convert_to_wav(
        self,
        input_path: str,
        output_path: Optional[str] = None
    ) -> str:
        """
        Convert audio file to WAV format using FFmpeg.

        Args:
            input_path: Path to input audio file
            output_path: Path for output WAV file (auto-generated if None)

        Returns:
            Path to converted WAV file

        Raises:
            FileNotFoundError: If input file doesn't exist or FFmpeg not available
            RuntimeError: If conversion fails
        """
        if not self.is_ffmpeg_available():
            raise FileNotFoundError(
                "FFmpeg is not available. Please install FFmpeg to use audio conversion."
            )

        input_file = Path(input_path)
        if not input_file.exists():
            raise FileNotFoundError(f"Input audio file not found: {input_path}")

        # Generate output path if not provided
        if output_path is None:
            output_path = str(input_file.with_suffix('.wav'))

        logger.info(f"Converting {input_path} to WAV format")

        try:
            import subprocess

            # Run FFmpeg conversion
            cmd = [
                "ffmpeg",
                "-y",  # Overwrite output file
                "-i", input_path,
                "-ac", str(self.channels),
                "-ar", str(self.sample_rate),
                output_path
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                timeout=60,
                text=True
            )

            if result.returncode != 0:
                raise RuntimeError(f"FFmpeg conversion failed: {result.stderr}")

            logger.info(f"Audio converted successfully: {output_path}")
            return output_path

        except subprocess.TimeoutExpired:
            raise RuntimeError("Audio conversion timed out (60s limit)")
        except Exception as e:
            logger.error(f"Audio conversion failed: {str(e)}")
            raise RuntimeError(f"Audio conversion failed: {str(e)}") from e

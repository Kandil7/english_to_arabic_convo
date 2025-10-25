"""Gradio web application for English to Arabic conversational AI."""

import logging
import os
import sys
from pathlib import Path
from typing import Tuple

import gradio as gr
import yaml

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.transcription import WhisperTranscriber
from src.models.translation import ArabicTranslator
from src.models.conversation import ArabicConversationGenerator
from src.utils.audio_processing import AudioProcessor

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/app.log', mode='a')
    ]
)
logger = logging.getLogger(__name__)


class EnglishToArabicApp:
    """Main application class for English to Arabic conversational AI."""

    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize the application with configuration.

        Args:
            config_path: Path to configuration YAML file
        """
        logger.info("Initializing English to Arabic Conversational AI")

        # Load configuration
        self.config = self._load_config(config_path)

        # Initialize audio processor
        self.audio_processor = AudioProcessor(
            max_duration_seconds=self.config['audio']['max_duration_seconds'],
            max_file_size_mb=self.config['audio']['max_file_size_mb'],
            sample_rate=self.config['audio']['sample_rate'],
            channels=self.config['audio']['channels']
        )

        # Initialize models
        logger.info("Loading models...")
        self._initialize_models()
        logger.info("All models loaded successfully")

    def _load_config(self, config_path: str) -> dict:
        """Load configuration from YAML file."""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except FileNotFoundError:
            logger.warning(f"Config file not found: {config_path}. Using defaults.")
            return self._get_default_config()
        except Exception as e:
            logger.error(f"Error loading config: {str(e)}. Using defaults.")
            return self._get_default_config()

    def _get_default_config(self) -> dict:
        """Return default configuration."""
        return {
            'models': {
                'whisper': {'model_name': 'base', 'device': 'auto', 'language': 'en'},
                'translation': {'model_name': 'Helsinki-NLP/opus-mt-en-ar', 'device': 'auto', 'max_length': 512},
                'conversation': {
                    'model_name': 'aubmindlab/aragpt2',
                    'device': 'auto',
                    'max_length': 50,
                    'temperature': 0.7,
                    'top_k': 50,
                    'top_p': 0.95
                }
            },
            'audio': {
                'sample_rate': 16000,
                'channels': 1,
                'max_duration_seconds': 300,
                'max_file_size_mb': 50
            },
            'app': {
                'title': 'English to Arabic Conversational AI',
                'description': 'Transcribe English audio, translate to Arabic, and generate conversational responses',
                'debug': True,
                'server_port': 7860
            }
        }

    def _initialize_models(self):
        """Initialize all ML models."""
        # Transcription model
        self.transcriber = WhisperTranscriber(
            model_name=self.config['models']['whisper']['model_name'],
            device=self.config['models']['whisper']['device'],
            language=self.config['models']['whisper']['language']
        )

        # Translation model
        self.translator = ArabicTranslator(
            model_name=self.config['models']['translation']['model_name'],
            device=self.config['models']['translation']['device'],
            max_length=self.config['models']['translation']['max_length']
        )

        # Conversation model
        self.conversation_generator = ArabicConversationGenerator(
            model_name=self.config['models']['conversation']['model_name'],
            device=self.config['models']['conversation']['device'],
            max_length=self.config['models']['conversation']['max_length'],
            temperature=self.config['models']['conversation']['temperature'],
            top_k=self.config['models']['conversation']['top_k'],
            top_p=self.config['models']['conversation']['top_p']
        )

    def process_audio(self, audio_file: str) -> Tuple[str, str, str, str]:
        """
        Process audio file through the complete pipeline.

        Args:
            audio_file: Path to uploaded audio file

        Returns:
            Tuple of (english_text, arabic_translation, conversational_arabic, status_message)
        """
        try:
            # Validate audio file
            is_valid, error_msg = self.audio_processor.validate_audio_file(audio_file)
            if not is_valid:
                logger.error(f"Audio validation failed: {error_msg}")
                return "", "", "", f"Error: {error_msg}"

            logger.info(f"Processing audio file: {audio_file}")

            # Step 1: Transcribe audio to English text
            logger.info("Step 1/3: Transcribing audio...")
            try:
                english_text = self.transcriber.transcribe_text_only(audio_file)
                if not english_text.strip():
                    return "", "", "", "Error: No speech detected in audio"
                logger.info(f"Transcription: {english_text[:100]}...")
            except Exception as e:
                logger.error(f"Transcription failed: {str(e)}")
                return "", "", "", f"Transcription Error: {str(e)}"

            # Step 2: Translate to Arabic
            logger.info("Step 2/3: Translating to Arabic...")
            try:
                arabic_translation = self.translator.translate(english_text)
                logger.info(f"Translation: {arabic_translation[:100]}...")
            except Exception as e:
                logger.error(f"Translation failed: {str(e)}")
                return english_text, "", "", f"Translation Error: {str(e)}"

            # Step 3: Generate conversational Arabic
            logger.info("Step 3/3: Generating conversational response...")
            try:
                conversational_arabic = self.conversation_generator.generate(arabic_translation)
                logger.info(f"Conversation: {conversational_arabic[:100]}...")
            except Exception as e:
                logger.error(f"Conversation generation failed: {str(e)}")
                return english_text, arabic_translation, "", f"Conversation Error: {str(e)}"

            logger.info("Processing completed successfully")
            return (
                english_text,
                arabic_translation,
                conversational_arabic,
                "Processing completed successfully!"
            )

        except Exception as e:
            logger.error(f"Unexpected error processing audio: {str(e)}")
            return "", "", "", f"Unexpected Error: {str(e)}"

    def create_interface(self) -> gr.Blocks:
        """
        Create and configure the Gradio interface.

        Returns:
            Gradio Blocks interface
        """
        with gr.Blocks(title=self.config['app']['title']) as interface:
            gr.Markdown(f"# {self.config['app']['title']}")
            gr.Markdown(self.config['app']['description'])
            gr.Markdown(
                "Upload an English audio file to get:\n"
                "1. English transcription\n"
                "2. Arabic translation\n"
                "3. Conversational Arabic response"
            )

            with gr.Row():
                with gr.Column():
                    audio_input = gr.Audio(
                        type="filepath",
                        label="Upload English Audio File"
                    )
                    process_btn = gr.Button("Process Audio", variant="primary")

                with gr.Column():
                    status_output = gr.Textbox(
                        label="Status",
                        interactive=False
                    )

            with gr.Row():
                with gr.Column():
                    english_output = gr.Textbox(
                        label="1. English Transcript",
                        lines=4,
                        interactive=False
                    )

                with gr.Column():
                    arabic_output = gr.Textbox(
                        label="2. Arabic Translation",
                        lines=4,
                        interactive=False,
                        rtl=True  # Right-to-left for Arabic
                    )

            with gr.Row():
                conversation_output = gr.Textbox(
                    label="3. Conversational Arabic Response",
                    lines=6,
                    interactive=False,
                    rtl=True  # Right-to-left for Arabic
                )

            # Model information section (collapsible)
            with gr.Accordion("Model Information", open=False):
                gr.Markdown(
                    f"**Transcription Model:** {self.config['models']['whisper']['model_name']}\n\n"
                    f"**Translation Model:** {self.config['models']['translation']['model_name']}\n\n"
                    f"**Conversation Model:** {self.config['models']['conversation']['model_name']}"
                )

            # Connect button to processing function
            process_btn.click(
                fn=self.process_audio,
                inputs=[audio_input],
                outputs=[english_output, arabic_output, conversation_output, status_output]
            )

            # Examples
            gr.Examples(
                examples=[],  # Add example audio files here if available
                inputs=[audio_input],
                label="Example Audio Files"
            )

        return interface

    def launch(
        self,
        share: bool = False,
        server_port: int = None,
        server_name: str = None
    ):
        """
        Launch the Gradio interface.

        Args:
            share: Whether to create a public share link
            server_port: Port to run the server on
            server_name: Server name/IP to bind to
        """
        interface = self.create_interface()

        port = server_port or self.config['app'].get('server_port', 7860)
        name = server_name or self.config['app'].get('server_name', '0.0.0.0')
        debug = self.config['app'].get('debug', True)

        logger.info(f"Launching interface on {name}:{port}")

        interface.launch(
            share=share,
            server_port=port,
            server_name=name,
            debug=debug
        )


def main():
    """Main entry point for the application."""
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)

    # Initialize and launch app
    app = EnglishToArabicApp()
    app.launch()


if __name__ == "__main__":
    main()

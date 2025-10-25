# English to Arabic Conversational AI

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kandil7/english_to_arabic_convo/blob/main/notebooks/demo.ipynb)

This project transcribes English audio to text, translates it to Arabic, and generates **natural, conversational Arabic responses** using open-source machine learning models. It features a production-ready architecture with comprehensive error handling, modular design, and an intuitive Gradio interface.

---

## Features

- **Speech-to-Text**: Transcribe English audio using OpenAI's Whisper model
- **Translation**: Convert English text to Arabic with MarianMT (Helsinki-NLP)
- **Conversational Arabic**: Generate informal/colloquial Arabic using AraGPT2
- **Interactive UI**: User-friendly Gradio web interface with real-time processing
- **Robust Error Handling**: Comprehensive validation and error messages
- **Modular Architecture**: Clean, maintainable code structure
- **Configurable**: YAML-based configuration for easy customization
- **Audio Validation**: File size, format, and duration checks

---

## Tech Stack

### Models
- [Whisper](https://github.com/openai/whisper) - Speech-to-Text (OpenAI)
- [MarianMT](https://huggingface.co/Helsinki-NLP/opus-mt-en-ar) - English to Arabic Translation (Helsinki-NLP)
- [AraGPT2](https://huggingface.co/aubmindlab/aragpt2) - Conversational Arabic Generation (AubmindLab)

### Frameworks & Libraries
- PyTorch - Deep learning framework
- Hugging Face Transformers - Model inference
- Gradio - Web interface
- PyYAML - Configuration management

### Language
- Python 3.8+

---

## Project Structure

```
english_to_arabic_convo/
├── src/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── transcription.py      # Whisper transcription module
│   │   ├── translation.py        # MarianMT translation module
│   │   └── conversation.py       # AraGPT2 conversation module
│   ├── utils/
│   │   ├── __init__.py
│   │   └── audio_processing.py   # Audio validation & processing
│   ├── __init__.py
│   └── app.py                    # Main Gradio application
├── notebooks/
│   └── demo.ipynb                # Jupyter notebook demo
├── tests/                        # Unit tests (to be added)
├── logs/                         # Application logs
├── config.yaml                   # Configuration file
├── requirements.txt              # Python dependencies
├── .gitignore                    # Git ignore rules
├── README.md                     # This file
├── CONTRIBUTING.md               # Contribution guidelines
├── LICENSE                       # License information
└── CHANGELOG.md                  # Version history
```

---

## Setup & Installation

### Prerequisites

1. **Python 3.8+** - [Download Python](https://www.python.org/downloads/)
2. **FFmpeg** - Required for audio conversion
   ```bash
   # Ubuntu/Debian
   sudo apt-get install ffmpeg

   # macOS
   brew install ffmpeg

   # Windows
   # Download from https://ffmpeg.org/download.html
   ```
3. **GPU (Optional but Recommended)** - For faster inference

### Installation Steps

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Kandil7/english-to-arabic-convo.git
   cd english-to-arabic-convo
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv

   # Activate on Linux/macOS
   source venv/bin/activate

   # Activate on Windows
   venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure the application** (optional):
   Edit `config.yaml` to customize model settings, audio parameters, etc.

---

## Usage

### Running the Web Application

```bash
python src/app.py
```

The Gradio interface will launch at `http://localhost:7860`

### Using the Jupyter Notebook

```bash
jupyter notebook notebooks/demo.ipynb
```

Or open directly in Google Colab using the badge at the top of this README.

### Using as a Python Module

```python
from src.models.transcription import WhisperTranscriber
from src.models.translation import ArabicTranslator
from src.models.conversation import ArabicConversationGenerator

# Initialize models
transcriber = WhisperTranscriber(model_name="base")
translator = ArabicTranslator()
conversation_gen = ArabicConversationGenerator()

# Process audio
english_text = transcriber.transcribe_text_only("audio.wav")
arabic_text = translator.translate(english_text)
conversational_arabic = conversation_gen.generate(arabic_text)

print(f"English: {english_text}")
print(f"Arabic: {arabic_text}")
print(f"Conversational: {conversational_arabic}")
```

---

## Configuration

Edit `config.yaml` to customize:

- **Model Selection**: Choose different Whisper sizes (tiny, base, small, medium, large)
- **Device**: Set to 'cuda', 'cpu', or 'auto'
- **Generation Parameters**: Adjust temperature, top_k, top_p for conversation generation
- **Audio Limits**: Set maximum file size and duration
- **Logging**: Configure log levels and output

Example configuration:

```yaml
models:
  whisper:
    model_name: "base"  # Options: tiny, base, small, medium, large, large-v2
    device: "auto"      # Options: auto, cuda, cpu
    language: "en"

  conversation:
    temperature: 0.7    # Higher = more creative (0.0-1.0)
    max_length: 50      # Maximum response length
```

---

## Examples

### Input Audio
*"Hello, how are you doing today?"*

### Output
- **English Transcript**: "Hello, how are you doing today?"
- **Arabic Translation**: "مرحبا، كيف حالك اليوم؟"
- **Conversational Arabic**: "أهلا! الحمد لله، أنا بخير. وأنت كيف حالك؟"

---

## Performance Tips

1. **Use GPU**: Significant speedup for all models
   ```bash
   # Check if GPU is available
   python -c "import torch; print(torch.cuda.is_available())"
   ```

2. **Choose Appropriate Whisper Model**:
   - `tiny` - Fastest, least accurate (~1GB RAM)
   - `base` - Good balance (default, ~1GB RAM)
   - `small` - Better accuracy (~2GB RAM)
   - `medium` - High accuracy (~5GB RAM)
   - `large-v2` - Best accuracy (~10GB RAM)

3. **Batch Processing**: Use batch methods for multiple files
   ```python
   # Translate multiple texts at once
   translations = translator.translate_batch(["text1", "text2", "text3"])
   ```

---

## Limitations & Known Issues

- **Whisper Language**: Currently configured for English input only
- **Arabic Dialect**: AraGPT2 may mix Modern Standard Arabic with dialects
- **Audio Length**: Very long audio files (>5 minutes) may be slow
- **Model Size**: All models together require ~5-10GB disk space and ~4-8GB RAM

---

## Troubleshooting

### Issue: "FFmpeg not found"
**Solution**: Install FFmpeg (see Prerequisites)

### Issue: "CUDA out of memory"
**Solution**:
- Use smaller Whisper model (e.g., 'base' instead of 'large')
- Set `device: "cpu"` in config.yaml
- Process shorter audio files

### Issue: Models downloading slowly
**Solution**: Models are cached after first download in `~/.cache/huggingface/`

### Issue: Arabic text not displaying correctly
**Solution**: Ensure your terminal/browser supports RTL (right-to-left) text

---

## Development

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black src/
```

### Type Checking
```bash
mypy src/
```

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Acknowledgments

- **OpenAI** - Whisper speech recognition model
- **Helsinki-NLP** - MarianMT translation models
- **AubmindLab** - AraGPT2 Arabic language model
- **Hugging Face** - Transformers library and model hosting
- **Gradio** - Web interface framework

---

## Citation

If you use this project in your research, please cite:

```bibtex
@software{english_to_arabic_convo,
  author = {Kandil7},
  title = {English to Arabic Conversational AI},
  year = {2024},
  url = {https://github.com/Kandil7/english-to-arabic-convo}
}
```

---

## Contact & Support

- **Issues**: [GitHub Issues](https://github.com/Kandil7/english-to-arabic-convo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Kandil7/english-to-arabic-convo/discussions)

---

## Roadmap

- [ ] Add unit tests
- [ ] Support for multiple Arabic dialects
- [ ] REST API endpoint
- [ ] Docker containerization
- [ ] Multi-language support (beyond English)
- [ ] Fine-tuning scripts for custom models
- [ ] Streaming audio support
- [ ] Mobile app interface

---

**Made with ❤️ for the Arabic NLP community**

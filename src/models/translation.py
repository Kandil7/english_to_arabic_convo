"""MarianMT-based English to Arabic translation module."""

import logging
from typing import List, Union, Dict, Any, Optional

import torch
from transformers import MarianMTModel, MarianTokenizer

logger = logging.getLogger(__name__)


class ArabicTranslator:
    """Handles English to Arabic translation using MarianMT."""

    def __init__(
        self,
        model_name: str = "Helsinki-NLP/opus-mt-en-ar",
        device: str = "auto",
        max_length: int = 512
    ):
        """
        Initialize the Arabic translator.

        Args:
            model_name: Hugging Face model identifier
            device: Device to run on ('auto', 'cuda', or 'cpu')
            max_length: Maximum length of generated sequences

        Raises:
            RuntimeError: If model or tokenizer fails to load
        """
        self.model_name = model_name
        self.max_length = max_length

        # Determine device
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        logger.info(f"Initializing translation model '{model_name}' on device '{self.device}'")

        try:
            # Load tokenizer
            self.tokenizer = MarianTokenizer.from_pretrained(model_name)
            logger.info(f"Tokenizer loaded successfully")

            # Load model
            self.model = MarianMTModel.from_pretrained(model_name)
            self.model.to(self.device)
            self.model.eval()  # Set to evaluation mode
            logger.info(f"Translation model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load translation model '{model_name}': {str(e)}")
            raise RuntimeError(f"Failed to load translation model: {str(e)}") from e

    def translate(
        self,
        text: Union[str, List[str]],
        max_length: Optional[int] = None,
        **kwargs
    ) -> Union[str, List[str]]:
        """
        Translate English text to Arabic.

        Args:
            text: English text or list of texts to translate
            max_length: Maximum length for translation (uses instance default if None)
            **kwargs: Additional arguments for model.generate()

        Returns:
            Translated Arabic text or list of texts

        Raises:
            ValueError: If input text is empty or invalid
            RuntimeError: If translation fails
        """
        # Validate input
        if not text:
            raise ValueError("Input text cannot be empty")

        if isinstance(text, str):
            is_batch = False
            texts = [text]
        elif isinstance(text, list):
            is_batch = True
            texts = text
            if not all(isinstance(t, str) for t in texts):
                raise ValueError("All items in text list must be strings")
            if not all(t.strip() for t in texts):
                raise ValueError("Text list contains empty strings")
        else:
            raise ValueError(f"Input must be string or list of strings, got {type(text)}")

        max_len = max_length or self.max_length

        logger.info(f"Translating {len(texts)} text(s) to Arabic")

        try:
            # Tokenize input
            inputs = self.tokenizer(
                texts,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=max_len
            )

            # Move inputs to device
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            # Generate translation
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_length=max_len,
                    **kwargs
                )

            # Decode outputs
            translations = [
                self.tokenizer.decode(output, skip_special_tokens=True)
                for output in outputs
            ]

            logger.info(f"Translation completed successfully")

            # Return single string or list based on input
            return translations if is_batch else translations[0]

        except Exception as e:
            logger.error(f"Translation failed: {str(e)}")
            raise RuntimeError(f"Translation failed: {str(e)}") from e

    def translate_batch(
        self,
        texts: List[str],
        batch_size: int = 8,
        **kwargs
    ) -> List[str]:
        """
        Translate multiple texts in batches for better performance.

        Args:
            texts: List of English texts to translate
            batch_size: Number of texts to process at once
            **kwargs: Additional arguments for translate()

        Returns:
            List of translated Arabic texts

        Raises:
            ValueError: If texts is empty or invalid
        """
        if not texts:
            raise ValueError("Text list cannot be empty")

        if batch_size < 1:
            raise ValueError("Batch size must be at least 1")

        logger.info(f"Translating {len(texts)} texts in batches of {batch_size}")

        results = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            batch_results = self.translate(batch, **kwargs)
            results.extend(batch_results if isinstance(batch_results, list) else [batch_results])

        return results

    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the loaded model.

        Returns:
            Dictionary with model information
        """
        return {
            "model_name": self.model_name,
            "device": self.device,
            "max_length": self.max_length,
            "is_cuda_available": torch.cuda.is_available(),
        }

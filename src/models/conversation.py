"""AraGPT2-based conversational Arabic generation module."""

import logging
from typing import Optional, Dict, Any, List

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

logger = logging.getLogger(__name__)


class ArabicConversationGenerator:
    """Handles conversational Arabic text generation using AraGPT2."""

    def __init__(
        self,
        model_name: str = "aubmindlab/aragpt2",
        device: str = "auto",
        max_length: int = 50,
        temperature: float = 0.7,
        top_k: int = 50,
        top_p: float = 0.95,
        no_repeat_ngram_size: int = 2,
        num_return_sequences: int = 1,
        do_sample: bool = True
    ):
        """
        Initialize the Arabic conversation generator.

        Args:
            model_name: Hugging Face model identifier
            device: Device to run on ('auto', 'cuda', or 'cpu')
            max_length: Maximum length of generated text
            temperature: Sampling temperature (higher = more random)
            top_k: Top-k sampling parameter
            top_p: Top-p (nucleus) sampling parameter
            no_repeat_ngram_size: Prevent repeating n-grams of this size
            num_return_sequences: Number of sequences to generate
            do_sample: Whether to use sampling (vs greedy decoding)

        Raises:
            RuntimeError: If model or tokenizer fails to load
        """
        self.model_name = model_name
        self.max_length = max_length
        self.temperature = temperature
        self.top_k = top_k
        self.top_p = top_p
        self.no_repeat_ngram_size = no_repeat_ngram_size
        self.num_return_sequences = num_return_sequences
        self.do_sample = do_sample

        # Determine device
        if device == "auto":
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device

        logger.info(f"Initializing conversation model '{model_name}' on device '{self.device}'")

        try:
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            logger.info(f"Tokenizer loaded successfully")

            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(model_name)
            self.model.to(self.device)
            self.model.eval()  # Set to evaluation mode
            logger.info(f"Conversation model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load conversation model '{model_name}': {str(e)}")
            raise RuntimeError(f"Failed to load conversation model: {str(e)}") from e

    def generate(
        self,
        prompt: str,
        max_length: Optional[int] = None,
        temperature: Optional[float] = None,
        top_k: Optional[int] = None,
        top_p: Optional[float] = None,
        no_repeat_ngram_size: Optional[int] = None,
        num_return_sequences: Optional[int] = None,
        do_sample: Optional[bool] = None,
        **kwargs
    ) -> str:
        """
        Generate conversational Arabic text from a prompt.

        Args:
            prompt: Input Arabic text to continue/respond to
            max_length: Override default max_length
            temperature: Override default temperature
            top_k: Override default top_k
            top_p: Override default top_p
            no_repeat_ngram_size: Override default no_repeat_ngram_size
            num_return_sequences: Override default num_return_sequences
            do_sample: Override default do_sample
            **kwargs: Additional arguments for model.generate()

        Returns:
            Generated conversational Arabic text

        Raises:
            ValueError: If prompt is empty or invalid
            RuntimeError: If generation fails
        """
        # Validate input
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        # Use instance defaults if not overridden
        max_len = max_length or self.max_length
        temp = temperature if temperature is not None else self.temperature
        k = top_k if top_k is not None else self.top_k
        p = top_p if top_p is not None else self.top_p
        no_repeat = no_repeat_ngram_size if no_repeat_ngram_size is not None else self.no_repeat_ngram_size
        num_seqs = num_return_sequences if num_return_sequences is not None else self.num_return_sequences
        sample = do_sample if do_sample is not None else self.do_sample

        logger.info(f"Generating conversational Arabic (max_length={max_len}, temp={temp})")

        try:
            # Tokenize input
            inputs = self.tokenizer(prompt, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            # Generate text
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_length=max_len,
                    temperature=temp,
                    top_k=k,
                    top_p=p,
                    no_repeat_ngram_size=no_repeat,
                    num_return_sequences=num_seqs,
                    do_sample=sample,
                    **kwargs
                )

            # Decode output
            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

            logger.info(f"Generation completed. Output length: {len(generated_text)} characters")

            return generated_text

        except Exception as e:
            logger.error(f"Text generation failed: {str(e)}")
            raise RuntimeError(f"Text generation failed: {str(e)}") from e

    def generate_multiple(
        self,
        prompt: str,
        num_sequences: int = 3,
        **kwargs
    ) -> List[str]:
        """
        Generate multiple conversational responses.

        Args:
            prompt: Input Arabic text to continue/respond to
            num_sequences: Number of different responses to generate
            **kwargs: Additional arguments for generate()

        Returns:
            List of generated conversational Arabic texts

        Raises:
            ValueError: If prompt is empty or num_sequences < 1
            RuntimeError: If generation fails
        """
        if num_sequences < 1:
            raise ValueError("num_sequences must be at least 1")

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        logger.info(f"Generating {num_sequences} conversational responses")

        try:
            # Tokenize input
            inputs = self.tokenizer(prompt, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            # Use provided kwargs or instance defaults
            generation_params = {
                "max_length": kwargs.get("max_length", self.max_length),
                "temperature": kwargs.get("temperature", self.temperature),
                "top_k": kwargs.get("top_k", self.top_k),
                "top_p": kwargs.get("top_p", self.top_p),
                "no_repeat_ngram_size": kwargs.get("no_repeat_ngram_size", self.no_repeat_ngram_size),
                "num_return_sequences": num_sequences,
                "do_sample": kwargs.get("do_sample", self.do_sample),
            }

            # Generate text
            with torch.no_grad():
                outputs = self.model.generate(**inputs, **generation_params)

            # Decode all outputs
            generated_texts = [
                self.tokenizer.decode(output, skip_special_tokens=True)
                for output in outputs
            ]

            logger.info(f"Generated {len(generated_texts)} responses")

            return generated_texts

        except Exception as e:
            logger.error(f"Multiple text generation failed: {str(e)}")
            raise RuntimeError(f"Multiple text generation failed: {str(e)}") from e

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
            "temperature": self.temperature,
            "top_k": self.top_k,
            "top_p": self.top_p,
            "is_cuda_available": torch.cuda.is_available(),
        }

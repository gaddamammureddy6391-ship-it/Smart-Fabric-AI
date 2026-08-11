import io
import base64
from PIL import Image

from google import genai
from google.genai import types
from groq import Groq
from mistralai.client import Mistral

import config.config as cfg


# Reusable client caches
_gemini_client = None
_groq_client = None
_mistral_client = None


def get_gemini_client():
    global _gemini_client
    if _gemini_client is None:
        if not cfg.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is missing. Please add it to your .env file.")
        _gemini_client = genai.Client(api_key=cfg.GEMINI_API_KEY)
    return _gemini_client


def get_groq_client():
    global _groq_client
    if _groq_client is None:
        if not cfg.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing. Please add it to your .env file.")
        _groq_client = Groq(api_key=cfg.GROQ_API_KEY)
    return _groq_client


def get_mistral_client():
    global _mistral_client
    if _mistral_client is None:
        if not cfg.MISTRAL_API_KEY:
            raise ValueError("MISTRAL_API_KEY is missing. Please add it to your .env file.")
        _mistral_client = Mistral(api_key=cfg.MISTRAL_API_KEY)
    return _mistral_client


def _pil_to_base64_jpeg(pil_img):
    buffered = io.BytesIO()
    # Ensure it's in RGB mode (required for JPEG)
    if pil_img.mode != "RGB":
        pil_img = pil_img.convert("RGB")
    pil_img.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


def generate_text(contents, system_instruction=None):
    """
    Generate text using the configured LLM provider (Groq, Mistral, or Gemini).
    Supports multimodal inputs (text and PIL Images).
    """
    # Normalize contents into a list
    if not isinstance(contents, list):
        contents = [contents]

    # Check for vision/multimodal requirements
    has_image = any(isinstance(item, Image.Image) or hasattr(item, "save") for item in contents)

    # Route based on configured provider
    provider = cfg.LLM_PROVIDER.lower()

    # Groq does not have vision models, so if we need vision, we must route it
    # to Mistral (if key available) or Gemini (if key available).
    if has_image and provider == "groq":
        if cfg.MISTRAL_API_KEY:
            provider = "mistral"
        elif cfg.GEMINI_API_KEY:
            provider = "gemini"
        else:
            raise ValueError(
                "Groq does not support vision models. "
                "Please configure MISTRAL_API_KEY or GEMINI_API_KEY in your .env file to enable fabric analysis."
            )

    if provider == "groq":
        client = get_groq_client()
        model = cfg.GROQ_TEXT_MODEL

        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})

        prompt_text = "\n".join(str(item) for item in contents)
        messages.append({"role": "user", "content": prompt_text})

        chat_completion = client.chat.completions.create(
            messages=messages,
            model=model,
            temperature=0.4,
        )
        response_text = chat_completion.choices[0].message.content

    elif provider == "mistral":
        client = get_mistral_client()
        model = cfg.MISTRAL_VISION_MODEL if has_image else cfg.MISTRAL_TEXT_MODEL

        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})

        if not has_image:
            prompt_text = "\n".join(str(item) for item in contents)
            messages.append({"role": "user", "content": prompt_text})
        else:
            content_parts = []
            for item in contents:
                if isinstance(item, Image.Image) or hasattr(item, "save"):
                    b64_data = _pil_to_base64_jpeg(item)
                    content_parts.append({
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{b64_data}"
                        }
                    })
                else:
                    content_parts.append({
                        "type": "text",
                        "text": str(item)
                    })
            messages.append({"role": "user", "content": content_parts})

        chat_completion = client.chat.complete(
            messages=messages,
            model=model,
            temperature=0.4,
        )
        response_text = chat_completion.choices[0].message.content

    else:
        # Fallback to Gemini
        client = get_gemini_client()
        config = types.GenerateContentConfig(
            temperature=0.4,
            system_instruction=system_instruction or None
        )
        response = client.models.generate_content(
            model=cfg.TEXT_MODEL,
            contents=contents,
            config=config
        )
        response_text = response.text

    if not response_text:
        raise RuntimeError("LLM returned an empty response.")

    return response_text


def generate_image(contents):
    """
    Stub for backward compatibility. Since Groq and Mistral do not support
    native image generation, this redirects to the Pollinations fallback in services layer,
    or uses Gemini if the provider is explicitly set to gemini.
    """
    if cfg.LLM_PROVIDER.lower() == "gemini":
        client = get_gemini_client()
        response = client.models.generate_content(
            model=cfg.IMAGE_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"]
            ),
        )
        return response
    # Return None for other providers to trigger the Pollinations fallback
    return None

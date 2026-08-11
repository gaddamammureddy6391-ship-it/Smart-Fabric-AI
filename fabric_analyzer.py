import json

from ai.llm_client import generate_text
from ai.prompt_builder import fabric_analysis_prompt


def clean_json_response(response_text):
    """
    Remove Markdown code fences from Gemini response.
    """

    text = response_text.strip()

    if text.startswith("```json"):
        text = text[7:]

    elif text.startswith("```"):
        text = text[3:]

    if text.endswith("```"):
        text = text[:-3]

    return text.strip()


def analyze_fabric_image(
    image,
    length_m,
    width_m,
    occasion,
    garment_type,
    preferences=""
):
    """
    Analyze a fabric image using Gemini.
    """

    prompt = fabric_analysis_prompt(
        length_m=length_m,
        width_m=width_m,
        occasion=occasion,
        garment_type=garment_type,
        preferences=preferences
    )

    try:

        response = generate_text(
            contents=[
                prompt,
                image
            ],
            system_instruction=(
                "You are an expert textile and fashion "
                "analysis assistant. Return valid JSON only."
            )
        )

        cleaned_response = clean_json_response(
            response
        )

        try:

            result = json.loads(
                cleaned_response
            )

        except json.JSONDecodeError:

            result = {
                "overview": response,
                "confidence": "Low",
                "raw_response": response
            }

        return result

    except Exception as error:

        raise RuntimeError(
            f"Fabric analysis failed: {error}"
        )
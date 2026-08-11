import json

from ai.llm_client import generate_text


def clean_json_response(response_text):
    """
    Clean Gemini JSON response.
    """

    text = response_text.strip()

    if text.startswith("```json"):
        text = text[7:]

    elif text.startswith("```"):
        text = text[3:]

    if text.endswith("```"):
        text = text[:-3]

    return text.strip()


def generate_design_spec(
    analysis,
    inputs,
    silhouette,
    neckline,
    sleeve,
    style,
    extra=""
):
    """
    Generate a complete garment design specification.
    """

    prompt = f"""
You are a professional fashion designer and
fabric-utilization specialist.

Create a practical garment design using the
following fabric information.

FABRIC ANALYSIS:
{json.dumps(analysis, indent=2, ensure_ascii=False)}

FABRIC INPUTS:
{json.dumps(inputs, indent=2, ensure_ascii=False)}

DESIGN PREFERENCES:

Silhouette:
{silhouette}

Neckline:
{neckline}

Sleeves:
{sleeve}

Fashion Style:
{style}

Additional Instructions:
{extra or "None"}

Your design must:

1. Match the available fabric.
2. Consider the fabric dimensions.
3. Minimize unnecessary fabric waste.
4. Be realistic to stitch.
5. Preserve the visible fabric pattern.
6. Provide practical construction suggestions.
7. Suggest suitable styling.

Return ONLY valid JSON.

Required JSON structure:

{{
    "design_summary": "...",
    "garment_details": "...",
    "fabric_usage": "...",
    "construction_details": "...",
    "styling": "...",
    "prompt": "..."
}}

The "prompt" field must be a detailed prompt
for an image-generation model.
"""

    try:

        response = generate_text(
            contents=prompt,
            system_instruction=(
                "You are an expert fashion designer. "
                "Return valid JSON only."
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
                "design_summary": response,
                "garment_details": "",
                "fabric_usage": "",
                "construction_details": "",
                "styling": "",
                "prompt": response
            }

        return result

    except Exception as error:

        raise RuntimeError(
            f"Design generation failed: {error}"
        )
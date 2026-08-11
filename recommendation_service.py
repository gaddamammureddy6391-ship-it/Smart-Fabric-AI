import json

from ai.llm_client import generate_text


def get_recommendations(analysis, inputs):
    """
    Generate garment recommendations based on
    fabric analysis and user inputs.
    """

    prompt = f"""
You are SmartFabric AI, an expert fashion
recommendation assistant.

Based on the following fabric analysis and
user information, recommend garments that
can realistically be made from the available
fabric.

FABRIC ANALYSIS:
{json.dumps(analysis, indent=2, ensure_ascii=False)}

USER INPUT:
{json.dumps(inputs, indent=2, ensure_ascii=False)}

Consider:

1. Fabric length.
2. Fabric width.
3. Fabric pattern.
4. Fabric texture.
5. Occasion.
6. Preferred garment.
7. Fabric waste.
8. Practical stitching requirements.

Return ONLY valid JSON.

Required structure:

{{
    "garments": [
        {{
            "name": "...",
            "reason": "...",
            "fabric_required_m": "...",
            "difficulty": "...",
            "waste_risk": "..."
        }},
        {{
            "name": "...",
            "reason": "...",
            "fabric_required_m": "...",
            "difficulty": "...",
            "waste_risk": "..."
        }},
        {{
            "name": "...",
            "reason": "...",
            "fabric_required_m": "...",
            "difficulty": "...",
            "waste_risk": "..."
        }}
    ],
    "saving_tips": [
        "...",
        "...",
        "..."
    ]
}}
"""

    response = ""

    try:

        response = generate_text(
            contents=prompt,
            system_instruction=(
                "You are an expert fashion recommendation "
                "assistant. Return valid JSON only."
            )
        )

        cleaned = response.strip()

        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]

        elif cleaned.startswith("```"):
            cleaned = cleaned[3:]

        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]

        return json.loads(cleaned.strip())

    except json.JSONDecodeError:

        return {
            "garments": [],
            "saving_tips": [],
            "raw_response": response
        }

    except Exception as error:

        raise RuntimeError(
            f"Recommendation generation failed: {error}"
        )
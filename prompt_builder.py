import json


# ---------------------------------------------------------
# Fabric Analysis Prompt
# ---------------------------------------------------------

def fabric_analysis_prompt(
    length_m,
    width_m,
    occasion,
    garment_type,
    preferences=""
):
    """
    Build the prompt used for fabric analysis.
    """

    return f"""
You are SmartFabric AI, an expert textile,
fashion and garment-design assistant.

Analyze the uploaded fabric image.

USER PROVIDED INFORMATION:

Fabric Length:
{length_m} meters

Fabric Width:
{width_m} meters

Occasion:
{occasion}

Preferred Garment:
{garment_type}

Additional Preferences:
{preferences or "None"}

Analyze the visible properties of the fabric.

Identify or estimate:

- Fabric type
- Dominant colors
- Pattern
- Texture
- Visual characteristics
- Suitable garment types
- Estimated usable fabric area
- Fabric waste risk
- Construction suggestions
- Care suggestions

IMPORTANT:

Do not claim an exact fiber composition if it
cannot be determined from the image.

Visual identification is an estimate.

Consider the provided length and width when
suggesting garments.

Return ONLY valid JSON.

Use exactly this structure:

{{
    "overview": "...",
    "fabric_type": "...",
    "colors": "...",
    "pattern": "...",
    "texture": "...",
    "estimated_usable_area_m2": "...",
    "best_garments": [
        "...",
        "...",
        "..."
    ],
    "construction_notes": "...",
    "care_notes": "...",
    "waste_risk": "...",
    "confidence": "..."
}}
"""


# ---------------------------------------------------------
# Design Generation Prompt
# ---------------------------------------------------------

def design_prompt(
    specification,
    analysis
):
    """
    Build an image-generation prompt.
    """

    return f"""
Create a realistic fashion design concept using
the uploaded fabric as the primary visual reference.

FABRIC ANALYSIS:

{json.dumps(
    analysis,
    indent=2,
    ensure_ascii=False
)}

DESIGN SPECIFICATION:

{json.dumps(
    specification,
    indent=2,
    ensure_ascii=False
)}

IMAGE REQUIREMENTS:

- Create a complete wearable garment.
- Preserve the fabric's visible color family.
- Preserve the fabric pattern.
- Preserve the approximate texture.
- Maintain realistic fabric draping.
- Use physically realistic stitching.
- Use realistic seams and folds.
- Follow the selected silhouette.
- Follow the selected neckline.
- Follow the selected sleeve design.
- Follow the selected fashion style.
- Avoid changing the fabric into another material.
- Avoid unrealistic garment construction.
- Present the garment clearly.
- Use a clean fashion-studio background.
- Produce a high-quality fashion visualization.

The final result should look like a realistic
fashion design concept created from the user's
actual fabric.
"""
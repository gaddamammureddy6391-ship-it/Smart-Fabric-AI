from ai.fabric_analyzer import analyze_fabric_image


def analyze_fabric(
    image,
    length_m,
    width_m,
    occasion,
    garment_type,
    preferences=""
):
    """
    Analyze uploaded fabric using the AI layer.
    """

    if image is None:
        raise ValueError("Fabric image is required.")

    if length_m <= 0:
        raise ValueError("Fabric length must be greater than 0.")

    if width_m <= 0:
        raise ValueError("Fabric width must be greater than 0.")

    result = analyze_fabric_image(
        image=image,
        length_m=length_m,
        width_m=width_m,
        occasion=occasion,
        garment_type=garment_type,
        preferences=preferences
    )

    return result
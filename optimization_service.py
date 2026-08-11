from utils.calculations import calculate_fabric_area


# Approximate fabric requirements.
# These are estimates and should not be treated
# as professional tailoring measurements.

GARMENT_REQUIREMENTS = {
    "Top": 1.5,
    "Kurti": 2.2,
    "Dress": 2.5,
    "Skirt": 1.8,
    "Anarkali": 3.5,
    "Saree Blouse": 1.0,
    "Co-ord Set": 2.5,
}


def calculate_available_area(
    length_m,
    width_m
):
    """
    Calculate total available fabric area.
    """

    return calculate_fabric_area(
        length_m,
        width_m
    )


def estimate_fabric_usage(
    garment_type,
    available_length
):
    """
    Estimate fabric usage for a garment.
    """

    required = GARMENT_REQUIREMENTS.get(
        garment_type,
        2.0
    )

    remaining = max(
        available_length - required,
        0
    )

    return {
        "garment_type": garment_type,
        "estimated_required_m": required,
        "available_m": available_length,
        "remaining_m": round(
            remaining,
            2
        )
    }


def calculate_waste_percentage(
    required_length,
    available_length
):
    """
    Estimate unused fabric percentage.
    """

    if available_length <= 0:
        return 100.0

    if required_length >= available_length:
        return 0.0

    waste = (
        (available_length - required_length)
        / available_length
    ) * 100

    return round(
        waste,
        2
    )


def optimize_garment_options(
    length_m,
    width_m,
    garment_options
):
    """
    Rank garment options based on fabric utilization.

    garment_options should be a list of dictionaries:

    [
        {
            "name": "Kurti",
            "required_m": 2.2
        }
    ]
    """

    results = []

    for garment in garment_options:

        name = garment.get(
            "name",
            "Unknown"
        )

        required = float(
            garment.get(
                "required_m",
                0
            )
        )

        waste = calculate_waste_percentage(
            required,
            length_m
        )

        results.append(
            {
                "name": name,
                "required_m": required,
                "available_m": length_m,
                "width_m": width_m,
                "waste_percentage": waste
            }
        )

    # Lower waste = better utilization
    results.sort(
        key=lambda item:
        item["waste_percentage"]
    )

    return results
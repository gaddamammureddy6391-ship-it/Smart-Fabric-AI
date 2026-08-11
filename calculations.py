def calculate_fabric_area(
    length_m,
    width_m
):
    """
    Calculate total fabric area in square meters.

    Formula:
        Area = Length × Width
    """

    if length_m <= 0:
        raise ValueError(
            "Length must be greater than 0."
        )

    if width_m <= 0:
        raise ValueError(
            "Width must be greater than 0."
        )

    return round(
        length_m * width_m,
        2
    )


def calculate_remaining_length(
    total_length,
    used_length
):
    """
    Calculate remaining fabric length.
    """

    if total_length < 0:
        raise ValueError(
            "Total length cannot be negative."
        )

    if used_length < 0:
        raise ValueError(
            "Used length cannot be negative."
        )

    remaining = max(
        total_length - used_length,
        0
    )

    return round(
        remaining,
        2
    )


def calculate_waste_length(
    total_length,
    used_length
):
    """
    Calculate unused fabric length.
    """

    return calculate_remaining_length(
        total_length,
        used_length
    )


def calculate_waste_percentage(
    total_length,
    used_length
):
    """
    Calculate estimated fabric waste percentage.
    """

    if total_length <= 0:
        raise ValueError(
            "Total length must be greater than 0."
        )

    if used_length < 0:
        raise ValueError(
            "Used length cannot be negative."
        )

    used_length = min(
        used_length,
        total_length
    )

    waste = (
        (total_length - used_length)
        / total_length
    ) * 100

    return round(
        waste,
        2
    )


def calculate_utilization_percentage(
    total_length,
    used_length
):
    """
    Calculate fabric utilization percentage.
    """

    if total_length <= 0:
        raise ValueError(
            "Total length must be greater than 0."
        )

    used_length = min(
        max(used_length, 0),
        total_length
    )

    utilization = (
        used_length / total_length
    ) * 100

    return round(
        utilization,
        2
    )


def estimate_required_area(
    garment_length_m,
    fabric_width_m
):
    """
    Estimate the fabric area required for
    a garment.

    This is an approximation, not a tailoring pattern.
    """

    if garment_length_m <= 0:
        raise ValueError(
            "Garment length must be greater than 0."
        )

    if fabric_width_m <= 0:
        raise ValueError(
            "Fabric width must be greater than 0."
        )

    return round(
        garment_length_m * fabric_width_m,
        2
    )


def compare_fabric_options(
    total_length,
    garment_options
):
    """
    Compare different garment options.

    Example input:

    [
        {
            "name": "Kurti",
            "required_m": 2.2
        },
        {
            "name": "Top",
            "required_m": 1.5
        }
    ]
    """

    results = []

    for option in garment_options:

        name = option.get(
            "name",
            "Unknown"
        )

        required = float(
            option.get(
                "required_m",
                0
            )
        )

        waste_percentage = (
            calculate_waste_percentage(
                total_length,
                required
            )
            if total_length > 0
            else 100
        )

        utilization = (
            calculate_utilization_percentage(
                total_length,
                required
            )
            if total_length > 0
            else 0
        )

        results.append(
            {
                "name": name,
                "required_m": required,
                "waste_percentage": waste_percentage,
                "utilization_percentage": utilization
            }
        )

    # Best utilization first
    results.sort(
        key=lambda item:
        item["utilization_percentage"],
        reverse=True
    )

    return results
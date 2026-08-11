from pathlib import Path


ALLOWED_IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}


def uploaded_file_size_mb(uploaded_file):
    """
    Return uploaded file size in MB.
    """

    if uploaded_file is None:
        return 0.0

    size_bytes = uploaded_file.size

    return round(
        size_bytes / (1024 * 1024),
        2
    )


def validate_image_file(
    uploaded_file,
    max_size_mb=10
):
    """
    Validate uploaded fabric image.
    """

    errors = []

    if uploaded_file is None:
        errors.append(
            "Please upload a fabric image."
        )
        return errors

    filename = uploaded_file.name

    extension = Path(
        filename
    ).suffix.lower()

    if extension not in ALLOWED_IMAGE_EXTENSIONS:

        errors.append(
            "Unsupported image format. "
            "Use JPG, JPEG, PNG or WEBP."
        )

    file_size = uploaded_file_size_mb(
        uploaded_file
    )

    if file_size > max_size_mb:

        errors.append(
            f"Image size must be below "
            f"{max_size_mb} MB."
        )

    if file_size <= 0:

        errors.append(
            "Uploaded image is empty."
        )

    return errors


def validate_fabric_dimensions(
    length_m,
    width_m
):
    """
    Validate fabric length and width.
    """

    errors = []

    if length_m is None:
        errors.append(
            "Fabric length is required."
        )

    elif length_m <= 0:
        errors.append(
            "Fabric length must be greater than 0."
        )

    if width_m is None:
        errors.append(
            "Fabric width is required."
        )

    elif width_m <= 0:
        errors.append(
            "Fabric width must be greater than 0."
        )

    if length_m is not None and length_m > 100:
        errors.append(
            "Fabric length cannot exceed 100 meters."
        )

    if width_m is not None and width_m > 5:
        errors.append(
            "Fabric width cannot exceed 5 meters."
        )

    return errors


def validate_fabric_inputs(
    length_m,
    width_m,
    occasion,
    garment_type
):
    """
    Validate all fabric-analysis inputs.
    """

    errors = []

    errors.extend(
        validate_fabric_dimensions(
            length_m,
            width_m
        )
    )

    if not occasion:
        errors.append(
            "Please select an occasion."
        )

    if not garment_type:
        errors.append(
            "Please select a garment type."
        )

    return errors


def validate_design_inputs(
    silhouette,
    neckline,
    sleeve,
    style
):
    """
    Validate design-generation inputs.
    """

    errors = []

    if not silhouette:
        errors.append(
            "Please select a silhouette."
        )

    if not neckline:
        errors.append(
            "Please select a neckline."
        )

    if not sleeve:
        errors.append(
            "Please select a sleeve style."
        )

    if not style:
        errors.append(
            "Please select a fashion style."
        )

    return errors
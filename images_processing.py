from io import BytesIO

from PIL import Image, ImageOps


# Supported image formats
SUPPORTED_FORMATS = {
    "JPEG",
    "PNG",
    "WEBP"
}


def prepare_image(uploaded_file):
    """
    Read and prepare an uploaded image for AI analysis.

    Returns:
        PIL.Image.Image
    """

    if uploaded_file is None:
        raise ValueError("No image was uploaded.")

    try:
        image = Image.open(uploaded_file)

        # Convert image to RGB
        if image.mode != "RGB":
            image = image.convert("RGB")

        # Correct image orientation using EXIF data
        image = ImageOps.exif_transpose(image)

        # Load pixel data to catch corrupt files early
        image.load()

        return image

    except Exception as error:
        raise ValueError(
            f"Invalid image file: {error}"
        )


def resize_image(
    image,
    max_width=1600,
    max_height=1600
):
    """
    Resize image while preserving aspect ratio.
    """

    if image is None:
        raise ValueError("Image is required.")

    image = image.copy()

    image.thumbnail(
        (max_width, max_height),
        Image.Resampling.LANCZOS
    )

    return image


def optimize_image(
    image,
    max_width=1600,
    max_height=1600,
    quality=90
):
    """
    Resize and optimize an image for AI processing.
    """

    image = resize_image(
        image,
        max_width,
        max_height
    )

    if image.mode != "RGB":
        image = image.convert("RGB")

    buffer = BytesIO()

    image.save(
        buffer,
        format="JPEG",
        quality=quality,
        optimize=True
    )

    buffer.seek(0)

    return Image.open(buffer)


def get_image_dimensions(image):
    """
    Return image width and height.
    """

    if image is None:
        raise ValueError("Image is required.")

    width, height = image.size

    return {
        "width": width,
        "height": height,
        "aspect_ratio": round(
            width / height,
            3
        ) if height else 0
    }
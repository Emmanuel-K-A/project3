from PIL import Image

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "GIF", "BMP"}


def validate_image(file_storage):
    """Validate an uploaded file is a real, supported image.

    Returns (Image, error_message). error_message is None on success.
    """
    if file_storage is None:
        return None, "No file uploaded. Use form field 'image'."

    if file_storage.filename == "":
        return None, "Empty filename."

    try:
        img = Image.open(file_storage.stream)
        img.verify()  # verify integrity without decoding fully
        # Re-open: verify() leaves the object unusable for further ops
        file_storage.stream.seek(0)
        img = Image.open(file_storage.stream)
        img.load()
    except Exception:
        return None, "File is not a valid image."

    if img.format not in ALLOWED_FORMATS:
        return None, f"Unsupported format '{img.format}'. Allowed: {', '.join(sorted(ALLOWED_FORMATS))}."

    return img, None

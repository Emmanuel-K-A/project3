from flask import Blueprint, jsonify, request, send_file
from .processing import (
    blur_image,
    grayscale_image,
    image_metadata,
    resize_image,
    rotate_image,
    thumbnail_image,
    pixelate_image,
    dither_image,
    ascii_image,
    to_bytes,
)
from .validators import validate_image

bp = Blueprint("api", __name__)


@bp.get("/health")
def health():
    return jsonify({"status": "ok"})


@bp.post("/metadata")
def metadata():
    """Return image metadata as JSON."""
    img, err = validate_image(request.files.get("image"))
    if err:
        return jsonify({"error": err}), 400
    return jsonify(image_metadata(img))


@bp.post("/process/<operation>")
def process(operation):
    """Process an uploaded image.

    Supported operations: resize, grayscale, blur, rotate, thumbnail.
    Query/form params:
      - resize: width, height
      - blur: radius
      - rotate: degrees
      - thumbnail: size
      - output_format (optional): png|jpeg|webp
    """
    img, err = validate_image(request.files.get("image"))
    if err:
        return jsonify({"error": err}), 400

    try:
        if operation == "resize":
            width = int(request.form.get("width", 0))
            height = int(request.form.get("height", 0))
            if width <= 0 or height <= 0 or width > 8000 or height > 8000:
                return jsonify({"error": "width and height must be 1-8000."}), 400
            img = resize_image(img, width, height)

        elif operation == "grayscale":
            img = grayscale_image(img)

        elif operation == "blur":
            radius = float(request.form.get("radius", 2.0))
            if radius < 0 or radius > 50:
                return jsonify({"error": "radius must be 0-50."}), 400
            img = blur_image(img, radius)

        elif operation == "rotate":
            degrees = float(request.form.get("degrees", 90))
            img = rotate_image(img, degrees)

        elif operation == "thumbnail":
            size = int(request.form.get("size", 128))
            if size <= 0 or size > 2000:
                return jsonify({"error": "size must be 1-2000."}), 400
            img = thumbnail_image(img, size)

        elif operation == "pixelate":
            block_size = int(request.form.get("block_size", 16))
            if block_size < 1 or block_size > 200:
                return jsonify({"error": "block_size must be 1-200."}), 400
            img = pixelate_image(img, block_size)

        elif operation == "dither":
            colors = int(request.form.get("colors", 4))
            if colors not in (2, 4, 8, 16, 256):
                return jsonify({"error": "colors must be 2, 4, 8, 16, or 256."}), 400
            img = dither_image(img, colors)

        elif operation == "ascii":
            width = int(request.form.get("width", 80))
            if width < 10 or width > 300:
                return jsonify({"error": "width must be 10-300."}), 400
            img = ascii_image(img, width)

         else:
            return jsonify({"error": f"Unknown operation '{operation}'."}), 404

    except ValueError as e:
        return jsonify({"error": f"Invalid parameter: {e}"}), 400
    except Exception:
        return jsonify({"error": "Processing failed."}), 500

    output_format = request.form.get("output_format", "PNG").upper()
    if output_format not in ("PNG", "JPEG", "WEBP"):
        return jsonify({"error": "output_format must be PNG, JPEG, or WEBP."}), 400

    buf = to_bytes(img, output_format)
    mimetype = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}[output_format]
    return send_file(buf, mimetype=mimetype, download_name=f"processed.{output_format.lower()}")


@bp.errorhandler(413)
def too_large(_):
    return jsonify({"error": "File too large. Max 10 MB."}), 413

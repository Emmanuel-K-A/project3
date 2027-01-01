
import io
from PIL import Image, ImageFilter, ImageOps

#------------For the ASCII Image Technique ------------
ASCII_CHARS = "@%#*+=-:. "  # dark -> light

#-----------FUNCTIONS---------------
def _to_bytes(img: Image.Image, fmt: str = "PNG") -> io.BytesIO:
    buf = io.BytesIO()
    if fmt.upper() == "JPEG" and img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    img.save(buf, format=fmt.upper())
    buf.seek(0)
    return buf


def resize_image(img: Image.Image, width: int, height: int) -> Image.Image:
    return img.resize((width, height), Image.LANCZOS)


def grayscale_image(img: Image.Image) -> Image.Image:
    return ImageOps.grayscale(img).convert("L")


def blur_image(img: Image.Image, radius: float = 2.0) -> Image.Image:
    return img.filter(ImageFilter.GaussianBlur(radius=radius))


def rotate_image(img: Image.Image, degrees: float) -> Image.Image:
    return img.rotate(degrees, expand=True)


def thumbnail_image(img: Image.Image, size: int = 128) -> Image.Image:
    img = img.copy()
    img.thumbnail((size, size), Image.LANCZOS)
    return img

def pixelate_image(img: Image.Image, block_size: int = 16) -> Image.Image:
    """Pixelate by downscaling then upscaling with NEAREST."""
    w, h = img.size
    small = img.resize(
        (max(1, w // block_size), max(1, h // block_size)),
        Image.NEAREST
    )
    return small.resize((w, h), Image.NEAREST)

def dither_image(img: Image.Image, colors: int = 4) -> Image.Image:
    """Floyd-Steinberg dithering to a reduced palette.
    colors must be 2, 4, 8, 16, or 256.
    """
    if colors not in (2, 4, 8, 16, 256):
        colors = 4
    # Convert to RGB first so palette quantization works consistently
    rgb = img.convert("RGB")
    # Pillow's quantize with dither=FLOYDSTEINBERG applies error diffusion
    quantized = rgb.quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                             dither=Image.Dither.FLOYDSTEINBERG)
    return quantized.convert("RGB")

def ascii_image(img: Image.Image, width: int = 80) -> Image.Image:
    """Render image as ASCII art, returned as an image (so the API
    can stream it back like any other operation).
    """
    # Character cells are roughly twice as tall as wide; compensate
    aspect = img.height / img.width
    height = max(1, int(width * aspect * 0.5))

    gray = ImageOps.grayscale(img).resize((width, height), Image.LANCZOS)
    pixels = gray.load()

    # Build a new image where each character cell is a block of pixels
    cell_w, cell_h = 8, 12
    out = Image.new("RGB", (width * cell_w, height * cell_h), (0, 0, 0))
    from PIL import ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 11)
    except Exception:
        font = ImageFont.load_default()

    draw = ImageDraw.Draw(out)
    for y in range(height):
        for x in range(width):
            # Map 0-255 luminance to character index (0=dark -> last char=space)
            idx = int((255 - pixels[x, y]) / 255 * (len(ASCII_CHARS) - 1))
            ch = ASCII_CHARS[idx]
            draw.text((x * cell_w, y * cell_h), ch, fill=(200, 200, 200), font=font)
    return out

def image_metadata(img: Image.Image) -> dict:
    return {
        "format": img.format,
        "mode": img.mode,
        "width": img.width,
        "height": img.height,
        "size_bytes": len(_to_bytes(img, img.format or "PNG").getvalue()),
    }


def to_bytes(img: Image.Image, fmt: str = "PNG") -> io.BytesIO:
    return _to_bytes(img, fmt)



import io
import pytest
from PIL import Image
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def make_image(fmt="PNG", size=(64, 64)):
    buf = io.BytesIO()
    Image.new("RGB", size, color=(200, 100, 50)).save(buf, format=fmt)
    buf.seek(0)
    return buf


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_metadata(client):
    r = client.post("/metadata", data={"image": (make_image(), "test.png")})
    assert r.status_code == 200
    data = r.get_json()
    assert data["width"] == 64 and data["height"] == 64
    assert data["format"] == "PNG"


def test_grayscale(client):
    r = client.post("/process/grayscale", data={"image": (make_image(), "test.png")})
    assert r.status_code == 200
    out = Image.open(io.BytesIO(r.data))
    assert out.mode == "L"


def test_resize(client):
    r = client.post(
        "/process/resize",
        data={"image": (make_image(), "test.png"), "width": "32", "height": "16"},
    )
    assert r.status_code == 200
    out = Image.open(io.BytesIO(r.data))
    assert out.size == (32, 16)


def test_pixelate(client):
    r = client.post("/process/pixelate",
                    data={"image": (make_image(), "test.png"), "block_size": "16"})
    assert r.status_code == 200

def test_dither(client):
    r = client.post("/process/dither",
                    data={"image": (make_image(), "test.png"), "colors": "4"})
    assert r.status_code == 200

def test_ascii(client):
    r = client.post("/process/ascii",
                    data={"image": (make_image(), "test.png"), "width": "60"})
    assert r.status_code == 200

def test_rejects_non_image(client):
    r = client.post(
        "/process/grayscale",
        data={"image": (io.BytesIO(b"not an image"), "fake.png")},
    )
    assert r.status_code == 400
    assert "valid image" in r.get_json()["error"]


def test_rejects_bad_resize_params(client):
    r = client.post(
        "/process/resize",
        data={"image": (make_image(), "test.png"), "width": "0", "height": "10"},
    )
    assert r.status_code == 400


from pathlib import Path
from datetime import datetime
from PIL import Image

from config import BASE_DIR


def save_upload(uploaded_file):
    if uploaded_file is None:
        return None
    upload_dir = BASE_DIR / "data" / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}_{Path(uploaded_file.name).name}"
    image = Image.open(uploaded_file).convert("RGB")
    image.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
    path = upload_dir / filename
    image.save(path)
    return str(path)

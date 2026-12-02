from PIL import Image


def prepare_image(uploaded_file, max_size=1600):
    image = Image.open(uploaded_file).convert("RGB")
    image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    return image

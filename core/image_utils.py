"""
Image optimization utilities.
"""

from PIL import Image
import io
from django.core.files.uploadedfile import InMemoryUploadedFile


def optimize_image(image_field, max_width=1920, quality=85):
    """
    Optimize uploaded image - resize and compress.

    Args:
        image_field: Django ImageField file
        max_width: Maximum width in pixels (default 1920)
        quality: JPEG quality 1-100 (default 85)

    Returns:
        Optimized InMemoryUploadedFile
    """
    try:
        img = Image.open(image_field)

        # Convert RGBA to RGB if needed (for JPEG)
        if img.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = background

        # Resize if too large
        if img.width > max_width:
            ratio = max_width / img.width
            new_height = int(img.height * ratio)
            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

        # Save to buffer
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=quality, optimize=True)
        output.seek(0)

        # Create new uploaded file
        return InMemoryUploadedFile(
            output,
            'ImageField',
            f"{image_field.name.split('.')[0]}.jpg",
            'image/jpeg',
            output.getbuffer().nbytes,
            None
        )
    except Exception as e:
        print(f"Image optimization failed: {e}")
        return image_field
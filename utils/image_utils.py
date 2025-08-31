import io
import base64
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont
import numpy as np
import cv2
import streamlit as st


def load_image_from_upload(uploaded_file):
    """Load image from Streamlit file upload"""
    try:
        image = Image.open(uploaded_file)
        return image
    except Exception as e:
        st.error(f"Error loading image: {str(e)}")
        return None


def pil_to_bytes(image, format='PNG'):
    """Convert PIL image to bytes"""
    img_buffer = io.BytesIO()
    image.save(img_buffer, format=format)
    img_buffer.seek(0)
    return img_buffer.getvalue()


def bytes_to_base64(img_bytes):
    """Convert image bytes to base64"""
    return base64.b64encode(img_bytes).decode()


def display_image_comparison(original, processed, title1="Original", title2="Processed"):
    """Display two images side by side for comparison"""
    col1, col2 = st.columns(2)
    with col1:
        st.subheader(title1)
        st.image(original, use_column_width=True)
    with col2:
        st.subheader(title2)
        st.image(processed, use_column_width=True)


def get_image_info(image):
    """Get basic information about an image"""
    info = {
        "format": image.format,
        "mode": image.mode,
        "size": image.size,
        "width": image.width,
        "height": image.height
    }

    # Calculate file size if possible
    if hasattr(image, 'fp') and image.fp:
        try:
            image.fp.seek(0, 2)  # Seek to end
            info["file_size"] = image.fp.tell()
            image.fp.seek(0)  # Reset
        except:
            info["file_size"] = "Unknown"

    return info


def create_download_button(image, filename, format='PNG'):
    """Create download button for processed image"""
    img_bytes = pil_to_bytes(image, format)
    st.download_button(
        label=f"Download {format}",
        data=img_bytes,
        file_name=f"{filename}.{format.lower()}",
        mime=f"image/{format.lower()}"
    )


def resize_image(image, width, height, maintain_aspect=True):
    """Resize image with optional aspect ratio maintenance"""
    if maintain_aspect:
        image.thumbnail((width, height), Image.Resampling.LANCZOS)
        return image
    else:
        return image.resize((width, height), Image.Resampling.LANCZOS)


def apply_filter(image, filter_type):
    """Apply various filters to image"""
    filters = {
        "Blur": ImageFilter.BLUR,
        "Sharpen": ImageFilter.SHARPEN,
        "Smooth": ImageFilter.SMOOTH,
        "Edge Enhance": ImageFilter.EDGE_ENHANCE,
        "Find Edges": ImageFilter.FIND_EDGES,
        "Emboss": ImageFilter.EMBOSS,
        "Contour": ImageFilter.CONTOUR
    }

    if filter_type in filters:
        return image.filter(filters[filter_type])
    return image


def adjust_brightness(image, factor):
    """Adjust image brightness"""
    enhancer = ImageEnhance.Brightness(image)
    return enhancer.enhance(factor)


def adjust_contrast(image, factor):
    """Adjust image contrast"""
    enhancer = ImageEnhance.Contrast(image)
    return enhancer.enhance(factor)


def adjust_saturation(image, factor):
    """Adjust image saturation"""
    enhancer = ImageEnhance.Color(image)
    return enhancer.enhance(factor)


def adjust_sharpness(image, factor):
    """Adjust image sharpness"""
    enhancer = ImageEnhance.Sharpness(image)
    return enhancer.enhance(factor)


def crop_image(image, left, top, right, bottom):
    """Crop image to specified bounds"""
    return image.crop((left, top, right, bottom))


def rotate_image(image, angle):
    """Rotate image by specified angle"""
    return image.rotate(angle, expand=True, fillcolor='white')


def flip_image(image, direction):
    """Flip image horizontally or vertically"""
    if direction == "horizontal":
        return image.transpose(Image.FLIP_LEFT_RIGHT)
    elif direction == "vertical":
        return image.transpose(Image.FLIP_TOP_BOTTOM)
    return image


def convert_to_grayscale(image):
    """Convert image to grayscale"""
    return image.convert('L')


def convert_to_rgba(image):
    """Convert image to RGBA"""
    return image.convert('RGBA')


def add_watermark(image, watermark_text, position=(10, 10), font_size=20):
    """Add text watermark to image"""
    # Create a copy to avoid modifying original
    img_copy = image.copy()
    draw = ImageDraw.Draw(img_copy)

    try:
        # Try to use a default font
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        # Fallback to default font
        font = ImageFont.load_default()

    draw.text(position, watermark_text, fill="white", font=font)
    return img_copy


def create_thumbnail(image, size=(128, 128)):
    """Create thumbnail of image"""
    image.thumbnail(size, Image.Resampling.LANCZOS)
    return image


def get_dominant_colors(image, num_colors=5):
    """Extract dominant colors from image"""
    # Convert to RGB if not already
    if image.mode != 'RGB':
        image = image.convert('RGB')

    # Resize for faster processing
    image = image.resize((100, 100))

    # Convert to numpy array
    data = np.array(image)
    data = data.reshape(-1, 3)

    # Use k-means clustering to find dominant colors
    from sklearn.cluster import KMeans
    kmeans = KMeans(n_clusters=num_colors, random_state=42)
    kmeans.fit(data)

    colors = kmeans.cluster_centers_.astype(int)
    return colors.tolist()


def create_histogram(image):
    """Create color histogram for image"""
    if image.mode != 'RGB':
        image = image.convert('RGB')

    # Get histogram data
    r_hist = image.split()[0].histogram()
    g_hist = image.split()[1].histogram()
    b_hist = image.split()[2].histogram()

    return {
        'red': r_hist,
        'green': g_hist,
        'blue': b_hist
    }

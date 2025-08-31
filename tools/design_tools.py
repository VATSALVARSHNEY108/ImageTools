import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import io
import os
from utils.image_utils import load_image_from_upload, create_download_button, display_image_comparison


def show_design_tools():
    st.title("🎨 Image Design & Drawing Tools")
    st.markdown("Create and design images with drawing tools, text overlay, and creative elements.")

    # Tool selection
    tool_options = [
        "Canvas Creator",
        "Drawing Tools",
        "Text Overlay",
        "Logo Maker",
        "Watermark Addition",
        "Collage Maker",
        "Frame & Border Addition",
        "Icon Generator",
        "Meme Generator",
        "Pattern Creator"
    ]

    selected_tool = st.selectbox("Select Design Tool:", tool_options)
    st.markdown("---")

    if selected_tool == "Canvas Creator":
        canvas_creator()
    elif selected_tool == "Drawing Tools":
        drawing_tools()
    elif selected_tool == "Text Overlay":
        text_overlay()
    elif selected_tool == "Logo Maker":
        logo_maker()
    elif selected_tool == "Watermark Addition":
        watermark_addition()
    elif selected_tool == "Collage Maker":
        collage_maker()
    elif selected_tool == "Frame & Border Addition":
        frame_border_addition()
    elif selected_tool == "Icon Generator":
        icon_generator()
    elif selected_tool == "Meme Generator":
        meme_generator()
    elif selected_tool == "Pattern Creator":
        pattern_creator()


def canvas_creator():
    st.subheader("Canvas Creator")
    st.write("Create a new blank canvas for drawing and design")

    col1, col2 = st.columns(2)

    with col1:
        width = st.number_input("Canvas Width (pixels):", min_value=100, max_value=4000, value=800)
        height = st.number_input("Canvas Height (pixels):", min_value=100, max_value=4000, value=600)

    with col2:
        background_color = st.color_picker("Background Color:", "#FFFFFF")
        canvas_format = st.selectbox("Canvas Format:", ["RGB", "RGBA"])

    if st.button("Create Canvas"):
        # Convert hex color to RGB
        bg_rgb = tuple(int(background_color[i:i + 2], 16) for i in (1, 3, 5))

        if canvas_format == "RGBA":
            canvas = Image.new("RGBA", (width, height), bg_rgb + (255,))
        else:
            canvas = Image.new("RGB", (width, height), bg_rgb)

        st.image(canvas, caption=f"New Canvas ({width}x{height})", use_column_width=True)
        create_download_button(canvas, "new_canvas", "PNG")


def drawing_tools():
    st.subheader("Drawing Tools")
    st.write("Add shapes, lines, and drawings to your images")

    uploaded_file = st.file_uploader("Choose an image file (optional - or create new canvas)",
                                     type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    # Canvas or uploaded image
    base_image = None
    if uploaded_file is not None:
        base_image = load_image_from_upload(uploaded_file)
    else:
        # Create new canvas option
        if st.checkbox("Create new canvas"):
            canvas_width = st.number_input("Width:", min_value=100, value=800)
            canvas_height = st.number_input("Height:", min_value=100, value=600)
            bg_color = st.color_picker("Background:", "#FFFFFF")

            bg_rgb = tuple(int(bg_color[i:i + 2], 16) for i in (1, 3, 5))
            base_image = Image.new("RGB", (canvas_width, canvas_height), bg_rgb)

    if base_image is not None:
        st.image(base_image, caption="Base Image", use_column_width=True)

        # Drawing options
        draw_type = st.selectbox("Drawing Type:",
                                 ["Rectangle", "Circle", "Line", "Text", "Arrow"])

        col1, col2 = st.columns(2)
        with col1:
            draw_color = st.color_picker("Drawing Color:", "#FF0000")
            line_width = st.slider("Line Width:", 1, 20, 3)

        with col2:
            fill_shape = st.checkbox("Fill Shape", value=False)
            fill_color = "#0000FF"
            if fill_shape:
                fill_color = st.color_picker("Fill Color:", "#0000FF")

        # Position inputs
        st.subheader("Position & Size")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            x1 = st.number_input("X1:", min_value=0, max_value=base_image.width, value=50)
        with col2:
            y1 = st.number_input("Y1:", min_value=0, max_value=base_image.height, value=50)
        with col3:
            x2 = st.number_input("X2:", min_value=0, max_value=base_image.width, value=200)
        with col4:
            y2 = st.number_input("Y2:", min_value=0, max_value=base_image.height, value=200)

        text_content = "Sample Text"
        font_size = 24
        if draw_type == "Text":
            text_content = st.text_input("Text:", "Sample Text")
            font_size = st.slider("Font Size:", 10, 100, 24)

        if st.button("Add Drawing"):
            result_image = add_drawing(
                base_image, draw_type, x1, y1, x2, y2,
                draw_color, line_width, fill_shape,
                fill_color if fill_shape else None,
                text_content if draw_type == "Text" else None,
                font_size if draw_type == "Text" else 24
            )

            display_image_comparison(base_image, result_image, "Original", "With Drawing")
            create_download_button(result_image, "drawing_result")


def add_drawing(image, draw_type, x1, y1, x2, y2, color, width, fill, fill_color, text, font_size):
    """Add drawing elements to image"""
    result = image.copy()
    draw = ImageDraw.Draw(result)

    # Convert color from hex to RGB
    color_rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    fill_rgb = None
    if fill_color:
        fill_rgb = tuple(int(fill_color[i:i + 2], 16) for i in (1, 3, 5))

    if draw_type == "Rectangle":
        if fill:
            draw.rectangle([x1, y1, x2, y2], fill=fill_rgb, outline=color_rgb, width=width)
        else:
            draw.rectangle([x1, y1, x2, y2], outline=color_rgb, width=width)

    elif draw_type == "Circle":
        if fill:
            draw.ellipse([x1, y1, x2, y2], fill=fill_rgb, outline=color_rgb, width=width)
        else:
            draw.ellipse([x1, y1, x2, y2], outline=color_rgb, width=width)

    elif draw_type == "Line":
        draw.line([x1, y1, x2, y2], fill=color_rgb, width=width)

    elif draw_type == "Text":
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()
        draw.text((x1, y1), text, fill=color_rgb, font=font)

    elif draw_type == "Arrow":
        # Draw arrow line
        draw.line([x1, y1, x2, y2], fill=color_rgb, width=width)

        # Calculate arrow head
        import math
        angle = math.atan2(y2 - y1, x2 - x1)
        arrow_length = 20
        arrow_angle = math.pi / 6

        # Arrow head points
        x3 = x2 - arrow_length * math.cos(angle - arrow_angle)
        y3 = y2 - arrow_length * math.sin(angle - arrow_angle)
        x4 = x2 - arrow_length * math.cos(angle + arrow_angle)
        y4 = y2 - arrow_length * math.sin(angle + arrow_angle)

        draw.line([x2, y2, x3, y3], fill=color_rgb, width=width)
        draw.line([x2, y2, x4, y4], fill=color_rgb, width=width)

    return result


def text_overlay():
    st.subheader("Text Overlay")
    st.write("Add text with custom fonts and styling to images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            # Text settings
            text_content = st.text_area("Text Content:", "Your text here")

            col1, col2 = st.columns(2)
            with col1:
                font_size = st.slider("Font Size:", 10, 200, 48)
                text_color = st.color_picker("Text Color:", "#FFFFFF")

            with col2:
                position_x = st.slider("Position X:", 0, image.width, image.width // 4)
                position_y = st.slider("Position Y:", 0, image.height, image.height // 4)

            # Advanced options
            with st.expander("Advanced Text Options"):
                add_shadow = st.checkbox("Add Shadow")
                shadow_color = "#000000"
                shadow_offset = 3
                if add_shadow:
                    shadow_color = st.color_picker("Shadow Color:", "#000000")
                    shadow_offset = st.slider("Shadow Offset:", 1, 10, 3)

                add_outline = st.checkbox("Add Outline")
                outline_color = "#000000"
                outline_width = 2
                if add_outline:
                    outline_color = st.color_picker("Outline Color:", "#000000")
                    outline_width = st.slider("Outline Width:", 1, 10, 2)

            if st.button("Add Text"):
                result_image = add_text_overlay(
                    image, text_content, position_x, position_y, font_size, text_color,
                    add_shadow, shadow_color if add_shadow else None, shadow_offset if add_shadow else 0,
                    add_outline, outline_color if add_outline else None, outline_width if add_outline else 0
                )

                display_image_comparison(image, result_image, "Original", "With Text")
                create_download_button(result_image, "text_overlay_result")


def add_text_overlay(image, text, x, y, size, color, shadow, shadow_color, shadow_offset, outline, outline_color,
                     outline_width):
    """Add text overlay with advanced styling"""
    result = image.copy()

    # Convert colors
    text_rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))

    # Try to load a font
    try:
        font = ImageFont.truetype("arial.ttf", size)
    except:
        font = ImageFont.load_default()

    # Create drawing context
    if outline or shadow:
        # Create a larger image for effects
        temp_img = Image.new('RGBA', (result.width + 50, result.height + 50), (0, 0, 0, 0))
        temp_draw = ImageDraw.Draw(temp_img)
        temp_x, temp_y = x + 25, y + 25

        # Add shadow
        if shadow:
            shadow_rgb = tuple(int(shadow_color[i:i + 2], 16) for i in (1, 3, 5))
            temp_draw.text((temp_x + shadow_offset, temp_y + shadow_offset), text,
                           fill=shadow_rgb + (128,), font=font)

        # Add outline
        if outline:
            outline_rgb = tuple(int(outline_color[i:i + 2], 16) for i in (1, 3, 5))
            for adj_x in range(-outline_width, outline_width + 1):
                for adj_y in range(-outline_width, outline_width + 1):
                    if adj_x * adj_x + adj_y * adj_y <= outline_width * outline_width:
                        temp_draw.text((temp_x + adj_x, temp_y + adj_y), text,
                                       fill=outline_rgb + (255,), font=font)

        # Add main text
        temp_draw.text((temp_x, temp_y), text, fill=text_rgb + (255,), font=font)

        # Paste onto original
        result = result.convert('RGBA')
        result.paste(temp_img, (-25, -25), temp_img)
        result = result.convert('RGB')
    else:
        # Simple text
        draw = ImageDraw.Draw(result)
        draw.text((x, y), text, fill=text_rgb, font=font)

    return result


def logo_maker():
    st.subheader("Logo Maker")
    st.write("Create simple logos and brand marks")

    # Logo type selection
    logo_type = st.selectbox("Logo Type:", ["Text Logo", "Shape Logo", "Icon + Text"])

    if logo_type == "Text Logo":
        text = st.text_input("Logo Text:", "Your Brand")

        col1, col2 = st.columns(2)
        with col1:
            canvas_size = st.selectbox("Canvas Size:", ["400x400", "600x200", "800x300", "Custom"])
            if canvas_size == "Custom":
                width = st.number_input("Width:", min_value=100, value=400)
                height = st.number_input("Height:", min_value=100, value=400)
            else:
                width, height = map(int, canvas_size.split('x'))

        with col2:
            bg_color = st.color_picker("Background Color:", "#FFFFFF")
            text_color = st.color_picker("Text Color:", "#000000")
            font_size = st.slider("Font Size:", 20, 200, 72)

        if st.button("Generate Text Logo"):
            logo = create_text_logo(text, width, height, bg_color, text_color, font_size)
            st.image(logo, caption="Generated Logo", use_column_width=True)
            create_download_button(logo, "text_logo", "PNG")

    elif logo_type == "Shape Logo":
        shape = st.selectbox("Shape:", ["Circle", "Square", "Triangle", "Diamond"])

        col1, col2 = st.columns(2)
        with col1:
            canvas_size = 400
            shape_color = st.color_picker("Shape Color:", "#FF6B6B")
            bg_color = st.color_picker("Background Color:", "#FFFFFF")

        with col2:
            add_text = st.checkbox("Add Text")
            text = "LOGO"
            text_color = "#FFFFFF"
            if add_text:
                text = st.text_input("Text:", "LOGO")
                text_color = st.color_picker("Text Color:", "#FFFFFF")

        if st.button("Generate Shape Logo"):
            logo = create_shape_logo(
                shape, canvas_size, shape_color, bg_color,
                text if add_text else None, text_color if add_text else None
            )
            st.image(logo, caption="Generated Logo", use_column_width=True)
            create_download_button(logo, "shape_logo", "PNG")


def create_text_logo(text, width, height, bg_color, text_color, font_size):
    """Create a text-based logo"""
    # Convert colors
    bg_rgb = tuple(int(bg_color[i:i + 2], 16) for i in (1, 3, 5))
    text_rgb = tuple(int(text_color[i:i + 2], 16) for i in (1, 3, 5))

    # Create canvas
    logo = Image.new("RGB", (width, height), bg_rgb)
    draw = ImageDraw.Draw(logo)

    # Try to load font
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    # Calculate text position (center)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = (width - text_width) // 2
    y = (height - text_height) // 2

    # Draw text
    draw.text((x, y), text, fill=text_rgb, font=font)

    return logo


def create_shape_logo(shape, size, shape_color, bg_color, text, text_color):
    """Create a shape-based logo"""
    # Convert colors
    bg_rgb = tuple(int(bg_color[i:i + 2], 16) for i in (1, 3, 5))
    shape_rgb = tuple(int(shape_color[i:i + 2], 16) for i in (1, 3, 5))

    # Create canvas
    logo = Image.new("RGB", (size, size), bg_rgb)
    draw = ImageDraw.Draw(logo)

    # Draw shape
    margin = size // 8
    if shape == "Circle":
        draw.ellipse([margin, margin, size - margin, size - margin], fill=shape_rgb)
    elif shape == "Square":
        draw.rectangle([margin, margin, size - margin, size - margin], fill=shape_rgb)
    elif shape == "Triangle":
        points = [
            (size // 2, margin),
            (margin, size - margin),
            (size - margin, size - margin)
        ]
        draw.polygon(points, fill=shape_rgb)
    elif shape == "Diamond":
        points = [
            (size // 2, margin),
            (size - margin, size // 2),
            (size // 2, size - margin),
            (margin, size // 2)
        ]
        draw.polygon(points, fill=shape_rgb)

    # Add text if specified
    if text:
        text_rgb = tuple(int(text_color[i:i + 2], 16) for i in (1, 3, 5))
        font_size = size // 8

        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        x = (size - text_width) // 2
        y = (size - text_height) // 2

        draw.text((x, y), text, fill=text_rgb, font=font)

    return logo


def watermark_addition():
    st.subheader("Watermark Addition")
    st.write("Add watermarks to protect your images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            watermark_type = st.selectbox("Watermark Type:", ["Text", "Image"])

            if watermark_type == "Text":
                watermark_text = st.text_input("Watermark Text:", "© Your Name")

                col1, col2 = st.columns(2)
                with col1:
                    position = st.selectbox("Position:",
                                            ["Bottom Right", "Bottom Left", "Top Right", "Top Left", "Center"])
                    font_size = st.slider("Font Size:", 10, 100, 24)

                with col2:
                    opacity = st.slider("Opacity:", 0, 100, 50)
                    color = st.color_picker("Color:", "#FFFFFF")

                if st.button("Add Text Watermark"):
                    watermarked = add_text_watermark(image, watermark_text, position, font_size, color, opacity)
                    display_image_comparison(image, watermarked, "Original", "Watermarked")
                    create_download_button(watermarked, "watermarked_image")

            else:
                watermark_file = st.file_uploader("Choose watermark image", type=['png'])
                if watermark_file is not None:
                    watermark_img = load_image_from_upload(watermark_file)

                    col1, col2 = st.columns(2)
                    with col1:
                        position = st.selectbox("Position:",
                                                ["Bottom Right", "Bottom Left", "Top Right", "Top Left", "Center"])
                        scale = st.slider("Scale:", 0.1, 1.0, 0.2)

                    with col2:
                        opacity = st.slider("Opacity:", 0, 100, 50)

                    if st.button("Add Image Watermark"):
                        watermarked = add_image_watermark(image, watermark_img, position, scale, opacity)
                        display_image_comparison(image, watermarked, "Original", "Watermarked")
                        create_download_button(watermarked, "watermarked_image")


def add_text_watermark(image, text, position, font_size, color, opacity):
    """Add text watermark to image"""
    # Create watermark image
    watermark = Image.new('RGBA', image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(watermark)

    # Convert color
    color_rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    color_rgba = color_rgb + (int(255 * opacity / 100),)

    # Try to load font
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    # Calculate position
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    if position == "Bottom Right":
        x = image.width - text_width - 20
        y = image.height - text_height - 20
    elif position == "Bottom Left":
        x = 20
        y = image.height - text_height - 20
    elif position == "Top Right":
        x = image.width - text_width - 20
        y = 20
    elif position == "Top Left":
        x = 20
        y = 20
    else:  # Center
        x = (image.width - text_width) // 2
        y = (image.height - text_height) // 2

    # Draw text
    draw.text((x, y), text, fill=color_rgba, font=font)

    # Composite with original
    if image.mode != 'RGBA':
        image = image.convert('RGBA')

    result = Image.alpha_composite(image, watermark)
    return result.convert('RGB')


def add_image_watermark(image, watermark, position, scale, opacity):
    """Add image watermark"""
    # Resize watermark
    new_width = int(watermark.width * scale)
    new_height = int(watermark.height * scale)
    watermark = watermark.resize((new_width, new_height), Image.Resampling.LANCZOS)

    # Ensure watermark has alpha channel
    if watermark.mode != 'RGBA':
        watermark = watermark.convert('RGBA')

    # Adjust opacity
    alpha = watermark.split()[-1]
    alpha = alpha.point(lambda p: int(p * opacity / 100))
    watermark.putalpha(alpha)

    # Calculate position
    if position == "Bottom Right":
        x = image.width - watermark.width - 20
        y = image.height - watermark.height - 20
    elif position == "Bottom Left":
        x = 20
        y = image.height - watermark.height - 20
    elif position == "Top Right":
        x = image.width - watermark.width - 20
        y = 20
    elif position == "Top Left":
        x = 20
        y = 20
    else:  # Center
        x = (image.width - watermark.width) // 2
        y = (image.height - watermark.height) // 2

    # Paste watermark
    if image.mode != 'RGBA':
        image = image.convert('RGBA')

    image.paste(watermark, (x, y), watermark)
    return image.convert('RGB')


def collage_maker():
    st.subheader("Collage Maker")
    st.write("Create photo collages from multiple images")

    uploaded_files = st.file_uploader(
        "Choose images for collage",
        type=['jpg', 'jpeg', 'png', 'bmp'],
        accept_multiple_files=True
    )

    if uploaded_files and len(uploaded_files) >= 2:
        st.write(f"Selected {len(uploaded_files)} images")

        # Collage layout
        layout = st.selectbox("Layout:", ["Grid", "Row", "Column"])

        cols = 2
        spacing = 10
        if layout == "Grid":
            cols = st.selectbox("Grid Columns:", [2, 3, 4])
            spacing = st.slider("Spacing (pixels):", 0, 50, 10)

        canvas_width = st.number_input("Canvas Width:", min_value=400, value=1200)
        canvas_height = st.number_input("Canvas Height:", min_value=400, value=800)

        if st.button("Create Collage"):
            collage = create_collage(uploaded_files, layout, cols if layout == "Grid" else 1,
                                     canvas_width, canvas_height, spacing)

            if collage is not None:
                st.image(collage, caption="Generated Collage", use_column_width=True)
                create_download_button(collage, "photo_collage")
            else:
                st.error("Failed to create collage. Please check your images.")


def create_collage(uploaded_files, layout, cols, width, height, spacing):
    """Create photo collage"""
    # Load images
    images = []
    for uploaded_file in uploaded_files:
        img = load_image_from_upload(uploaded_file)
        if img:
            images.append(img)

    if not images:
        return None

    # Create canvas
    collage = Image.new('RGB', (width, height), 'white')

    if layout == "Grid":
        rows = (len(images) + cols - 1) // cols
        cell_width = (width - spacing * (cols + 1)) // cols
        cell_height = (height - spacing * (rows + 1)) // rows

        for i, img in enumerate(images):
            row = i // cols
            col = i % cols

            # Resize image to fit cell
            img_resized = img.copy()
            img_resized.thumbnail((cell_width, cell_height), Image.Resampling.LANCZOS)

            # Calculate position (center in cell)
            x = spacing + col * (cell_width + spacing) + (cell_width - img_resized.width) // 2
            y = spacing + row * (cell_height + spacing) + (cell_height - img_resized.height) // 2

            collage.paste(img_resized, (x, y))

    elif layout == "Row":
        cell_width = (width - spacing * (len(images) + 1)) // len(images)
        cell_height = height - 2 * spacing

        for i, img in enumerate(images):
            img_resized = img.copy()
            img_resized.thumbnail((cell_width, cell_height), Image.Resampling.LANCZOS)

            x = spacing + i * (cell_width + spacing) + (cell_width - img_resized.width) // 2
            y = spacing + (cell_height - img_resized.height) // 2

            collage.paste(img_resized, (x, y))

    else:  # Column
        cell_width = width - 2 * spacing
        cell_height = (height - spacing * (len(images) + 1)) // len(images)

        for i, img in enumerate(images):
            img_resized = img.copy()
            img_resized.thumbnail((cell_width, cell_height), Image.Resampling.LANCZOS)

            x = spacing + (cell_width - img_resized.width) // 2
            y = spacing + i * (cell_height + spacing) + (cell_height - img_resized.height) // 2

            collage.paste(img_resized, (x, y))

    return collage


def frame_border_addition():
    st.subheader("Frame & Border Addition")
    st.write("Add decorative frames and borders to images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            frame_type = st.selectbox("Frame Type:",
                                      ["Simple Border", "Shadow Frame", "Rounded Corners", "Double Border"])

            col1, col2 = st.columns(2)
            with col1:
                border_width = st.slider("Border Width:", 5, 100, 20)
                border_color = st.color_picker("Border Color:", "#000000")

            with col2:
                shadow_offset = 15
                shadow_color = "#808080"
                corner_radius = 30
                if frame_type == "Shadow Frame":
                    shadow_offset = st.slider("Shadow Offset:", 5, 50, 15)
                    shadow_color = st.color_picker("Shadow Color:", "#808080")
                elif frame_type == "Rounded Corners":
                    corner_radius = st.slider("Corner Radius:", 10, 100, 30)

            if st.button("Add Frame"):
                if frame_type == "Simple Border":
                    framed = add_simple_border(image, border_width, border_color)
                elif frame_type == "Shadow Frame":
                    framed = add_shadow_frame(image, border_width, border_color, shadow_offset, shadow_color)
                elif frame_type == "Rounded Corners":
                    framed = add_rounded_corners(image, corner_radius, border_width, border_color)
                else:  # Double Border
                    framed = add_double_border(image, border_width, border_color)

                display_image_comparison(image, framed, "Original", "Framed")
                create_download_button(framed, "framed_image")


def add_simple_border(image, width, color):
    """Add simple colored border"""
    color_rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))

    new_width = image.width + 2 * width
    new_height = image.height + 2 * width

    bordered = Image.new('RGB', (new_width, new_height), color_rgb)
    bordered.paste(image, (width, width))

    return bordered


def add_shadow_frame(image, border_width, border_color, shadow_offset, shadow_color):
    """Add frame with shadow effect"""
    border_rgb = tuple(int(border_color[i:i + 2], 16) for i in (1, 3, 5))
    shadow_rgb = tuple(int(shadow_color[i:i + 2], 16) for i in (1, 3, 5))

    # Calculate dimensions
    total_width = image.width + 2 * border_width + shadow_offset
    total_height = image.height + 2 * border_width + shadow_offset

    # Create canvas
    canvas = Image.new('RGB', (total_width, total_height), 'white')

    # Draw shadow
    shadow = Image.new('RGB', (image.width + 2 * border_width, image.height + 2 * border_width), shadow_rgb)
    canvas.paste(shadow, (shadow_offset, shadow_offset))

    # Draw border
    border = Image.new('RGB', (image.width + 2 * border_width, image.height + 2 * border_width), border_rgb)
    canvas.paste(border, (0, 0))

    # Paste image
    canvas.paste(image, (border_width, border_width))

    return canvas


def add_rounded_corners(image, radius, border_width, border_color):
    """Add rounded corners with border"""
    # Create mask for rounded corners
    mask = Image.new('L', image.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, image.width, image.height], radius=radius, fill=255)

    # Apply mask to image
    rounded_img = Image.new('RGBA', image.size, (0, 0, 0, 0))
    rounded_img.paste(image, mask=mask)

    # Add border
    if border_width > 0:
        border_rgb = tuple(int(border_color[i:i + 2], 16) for i in (1, 3, 5))
        bordered = Image.new('RGB',
                             (image.width + 2 * border_width, image.height + 2 * border_width),
                             border_rgb)

        # Create rounded border mask
        border_mask = Image.new('L', bordered.size, 0)
        border_draw = ImageDraw.Draw(border_mask)
        border_draw.rounded_rectangle([0, 0, bordered.width, bordered.height],
                                      radius=radius + border_width, fill=255)

        # Paste rounded image
        if rounded_img.mode != 'RGBA':
            rounded_img = rounded_img.convert('RGBA')
        bordered = bordered.convert('RGBA')
        bordered.paste(rounded_img, (border_width, border_width), rounded_img)

        return bordered.convert('RGB')

    return rounded_img.convert('RGB')


def add_double_border(image, width, color):
    """Add double border effect"""
    color_rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))

    # First border
    first_border = add_simple_border(image, width, color)

    # Second border (lighter color)
    lighter_color = tuple(min(255, c + 50) for c in color_rgb)
    lighter_hex = "#{:02x}{:02x}{:02x}".format(*lighter_color)

    second_border = add_simple_border(first_border, width // 2, lighter_hex)

    return second_border


def icon_generator():
    st.subheader("Icon Generator")
    st.write("Generate simple icons and symbols")

    icon_type = st.selectbox("Icon Type:", ["Geometric", "Letter", "Number", "Symbol"])

    col1, col2 = st.columns(2)
    with col1:
        size = st.selectbox("Icon Size:", ["64x64", "128x128", "256x256", "512x512"])
        width, height = map(int, size.split('x'))

    with col2:
        bg_color = st.color_picker("Background Color:", "#4285F4")
        fg_color = st.color_picker("Foreground Color:", "#FFFFFF")

    letter = "A"
    number = "1"
    symbol = "★"
    shape = "Circle"

    if icon_type == "Letter":
        letter = st.text_input("Letter:", "A").upper()[:1]
    elif icon_type == "Number":
        number = st.text_input("Number:", "1")[:2]
    elif icon_type == "Symbol":
        symbol = st.selectbox("Symbol:", ["★", "♥", "♦", "●", "▲", "■"])
    elif icon_type == "Geometric":
        shape = st.selectbox("Shape:", ["Circle", "Square", "Triangle", "Diamond", "Hexagon"])

    if st.button("Generate Icon"):
        if icon_type == "Letter":
            icon = create_letter_icon(letter, width, height, bg_color, fg_color)
        elif icon_type == "Number":
            icon = create_letter_icon(number, width, height, bg_color, fg_color)
        elif icon_type == "Symbol":
            icon = create_letter_icon(symbol, width, height, bg_color, fg_color)
        else:  # Geometric
            icon = create_geometric_icon(shape, width, height, bg_color, fg_color)

        st.image(icon, caption="Generated Icon", width=200)
        create_download_button(icon, "generated_icon", "PNG")


def create_letter_icon(content, width, height, bg_color, fg_color):
    """Create letter/number/symbol icon"""
    bg_rgb = tuple(int(bg_color[i:i + 2], 16) for i in (1, 3, 5))
    fg_rgb = tuple(int(fg_color[i:i + 2], 16) for i in (1, 3, 5))

    icon = Image.new('RGB', (width, height), bg_rgb)
    draw = ImageDraw.Draw(icon)

    # Calculate font size
    font_size = min(width, height) // 2

    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    # Calculate text position
    bbox = draw.textbbox((0, 0), content, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = (width - text_width) // 2
    y = (height - text_height) // 2

    draw.text((x, y), content, fill=fg_rgb, font=font)

    return icon


def create_geometric_icon(shape, width, height, bg_color, fg_color):
    """Create geometric shape icon"""
    bg_rgb = tuple(int(bg_color[i:i + 2], 16) for i in (1, 3, 5))
    fg_rgb = tuple(int(fg_color[i:i + 2], 16) for i in (1, 3, 5))

    icon = Image.new('RGB', (width, height), bg_rgb)
    draw = ImageDraw.Draw(icon)

    margin = min(width, height) // 6

    if shape == "Circle":
        draw.ellipse([margin, margin, width - margin, height - margin], fill=fg_rgb)
    elif shape == "Square":
        draw.rectangle([margin, margin, width - margin, height - margin], fill=fg_rgb)
    elif shape == "Triangle":
        points = [
            (width // 2, margin),
            (margin, height - margin),
            (width - margin, height - margin)
        ]
        draw.polygon(points, fill=fg_rgb)
    elif shape == "Diamond":
        points = [
            (width // 2, margin),
            (width - margin, height // 2),
            (width // 2, height - margin),
            (margin, height // 2)
        ]
        draw.polygon(points, fill=fg_rgb)
    elif shape == "Hexagon":
        points = []
        import math
        for i in range(6):
            angle = i * math.pi / 3
            x = width // 2 + (width // 3) * math.cos(angle)
            y = height // 2 + (height // 3) * math.sin(angle)
            points.append((x, y))
        draw.polygon(points, fill=fg_rgb)

    return icon


def meme_generator():
    st.subheader("Meme Generator")
    st.write("Create memes with top and bottom text")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Meme Base Image", use_column_width=True)

            col1, col2 = st.columns(2)
            with col1:
                top_text = st.text_input("Top Text:", "TOP TEXT")
                bottom_text = st.text_input("Bottom Text:", "BOTTOM TEXT")

            with col2:
                font_size = st.slider("Font Size:", 20, 100, 48)
                text_color = st.color_picker("Text Color:", "#FFFFFF")
                outline_color = st.color_picker("Outline Color:", "#000000")

            if st.button("Generate Meme"):
                meme = create_meme(image, top_text, bottom_text, font_size, text_color, outline_color)

                display_image_comparison(image, meme, "Original", "Meme")
                create_download_button(meme, "generated_meme")


def create_meme(image, top_text, bottom_text, font_size, text_color, outline_color):
    """Create meme with top and bottom text"""
    meme = image.copy()
    draw = ImageDraw.Draw(meme)

    # Convert colors
    text_rgb = tuple(int(text_color[i:i + 2], 16) for i in (1, 3, 5))
    outline_rgb = tuple(int(outline_color[i:i + 2], 16) for i in (1, 3, 5))

    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    # Top text
    if top_text:
        bbox = draw.textbbox((0, 0), top_text, font=font)
        text_width = bbox[2] - bbox[0]
        x = (image.width - text_width) // 2
        y = 20

        # Draw outline
        for adj_x in range(-2, 3):
            for adj_y in range(-2, 3):
                if adj_x * adj_x + adj_y * adj_y <= 4:
                    draw.text((x + adj_x, y + adj_y), top_text, fill=outline_rgb, font=font)

        # Draw main text
        draw.text((x, y), top_text, fill=text_rgb, font=font)

    # Bottom text
    if bottom_text:
        bbox = draw.textbbox((0, 0), bottom_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (image.width - text_width) // 2
        y = image.height - text_height - 20

        # Draw outline
        for adj_x in range(-2, 3):
            for adj_y in range(-2, 3):
                if adj_x * adj_x + adj_y * adj_y <= 4:
                    draw.text((x + adj_x, y + adj_y), bottom_text, fill=outline_rgb, font=font)

        # Draw main text
        draw.text((x, y), bottom_text, fill=text_rgb, font=font)

    return meme


def pattern_creator():
    st.subheader("Pattern Creator")
    st.write("Create repeating patterns and backgrounds")

    pattern_type = st.selectbox("Pattern Type:", ["Geometric", "Dots", "Stripes", "Checkerboard"])

    col1, col2 = st.columns(2)
    with col1:
        canvas_width = st.number_input("Canvas Width:", min_value=100, value=600)
        canvas_height = st.number_input("Canvas Height:", min_value=100, value=400)

    with col2:
        primary_color = st.color_picker("Primary Color:", "#FF6B6B")
        secondary_color = st.color_picker("Secondary Color:", "#4ECDC4")

    shape = "Circle"
    spacing = 40
    dot_size = 15
    stripe_width = 20
    direction = "Horizontal"
    square_size = 30

    if pattern_type == "Geometric":
        shape = st.selectbox("Shape:", ["Circle", "Square", "Triangle"])
        spacing = st.slider("Spacing:", 10, 100, 40)
    elif pattern_type == "Dots":
        dot_size = st.slider("Dot Size:", 5, 50, 15)
        spacing = st.slider("Spacing:", 10, 100, 30)
    elif pattern_type == "Stripes":
        stripe_width = st.slider("Stripe Width:", 5, 100, 20)
        direction = st.selectbox("Direction:", ["Horizontal", "Vertical", "Diagonal"])
    else:  # Checkerboard
        square_size = st.slider("Square Size:", 10, 100, 30)

    if st.button("Generate Pattern"):
        if pattern_type == "Geometric":
            pattern = create_geometric_pattern(canvas_width, canvas_height, shape,
                                               primary_color, secondary_color, spacing)
        elif pattern_type == "Dots":
            pattern = create_dot_pattern(canvas_width, canvas_height, dot_size,
                                         primary_color, secondary_color, spacing)
        elif pattern_type == "Stripes":
            pattern = create_stripe_pattern(canvas_width, canvas_height, stripe_width,
                                            primary_color, secondary_color, direction)
        else:  # Checkerboard
            pattern = create_checkerboard_pattern(canvas_width, canvas_height, square_size,
                                                  primary_color, secondary_color)

        st.image(pattern, caption="Generated Pattern", use_column_width=True)
        create_download_button(pattern, "generated_pattern")


def create_geometric_pattern(width, height, shape, color1, color2, spacing):
    """Create geometric pattern"""
    # Convert colors
    bg_rgb = tuple(int(color2[i:i + 2], 16) for i in (1, 3, 5))
    shape_rgb = tuple(int(color1[i:i + 2], 16) for i in (1, 3, 5))

    pattern = Image.new('RGB', (width, height), bg_rgb)
    draw = ImageDraw.Draw(pattern)

    shape_size = spacing // 2

    for y in range(0, height + spacing, spacing):
        for x in range(0, width + spacing, spacing):
            if shape == "Circle":
                draw.ellipse([x - shape_size // 2, y - shape_size // 2,
                              x + shape_size // 2, y + shape_size // 2], fill=shape_rgb)
            elif shape == "Square":
                draw.rectangle([x - shape_size // 2, y - shape_size // 2,
                                x + shape_size // 2, y + shape_size // 2], fill=shape_rgb)
            elif shape == "Triangle":
                points = [
                    (x, y - shape_size // 2),
                    (x - shape_size // 2, y + shape_size // 2),
                    (x + shape_size // 2, y + shape_size // 2)
                ]
                draw.polygon(points, fill=shape_rgb)

    return pattern


def create_dot_pattern(width, height, dot_size, color1, color2, spacing):
    """Create dot pattern"""
    bg_rgb = tuple(int(color2[i:i + 2], 16) for i in (1, 3, 5))
    dot_rgb = tuple(int(color1[i:i + 2], 16) for i in (1, 3, 5))

    pattern = Image.new('RGB', (width, height), bg_rgb)
    draw = ImageDraw.Draw(pattern)

    for y in range(0, height + spacing, spacing):
        for x in range(0, width + spacing, spacing):
            draw.ellipse([x - dot_size // 2, y - dot_size // 2,
                          x + dot_size // 2, y + dot_size // 2], fill=dot_rgb)

    return pattern


def create_stripe_pattern(width, height, stripe_width, color1, color2, direction):
    """Create stripe pattern"""
    color1_rgb = tuple(int(color1[i:i + 2], 16) for i in (1, 3, 5))
    color2_rgb = tuple(int(color2[i:i + 2], 16) for i in (1, 3, 5))

    pattern = Image.new('RGB', (width, height), color2_rgb)
    draw = ImageDraw.Draw(pattern)

    if direction == "Horizontal":
        for y in range(0, height, stripe_width * 2):
            draw.rectangle([0, y, width, y + stripe_width], fill=color1_rgb)
    elif direction == "Vertical":
        for x in range(0, width, stripe_width * 2):
            draw.rectangle([x, 0, x + stripe_width, height], fill=color1_rgb)
    else:  # Diagonal
        # Create diagonal stripes using polygon
        stripe_spacing = stripe_width * 2
        for offset in range(-height, width + height, stripe_spacing):
            points = [
                (offset, 0),
                (offset + stripe_width, 0),
                (offset + stripe_width + height, height),
                (offset + height, height)
            ]
            draw.polygon(points, fill=color1_rgb)

    return pattern


def create_checkerboard_pattern(width, height, square_size, color1, color2):
    """Create checkerboard pattern"""
    color1_rgb = tuple(int(color1[i:i + 2], 16) for i in (1, 3, 5))
    color2_rgb = tuple(int(color2[i:i + 2], 16) for i in (1, 3, 5))

    pattern = Image.new('RGB', (width, height), color2_rgb)
    draw = ImageDraw.Draw(pattern)

    for y in range(0, height, square_size):
        for x in range(0, width, square_size):
            # Alternate colors based on position
            if (x // square_size + y // square_size) % 2 == 0:
                draw.rectangle([x, y, x + square_size, y + square_size], fill=color1_rgb)

    return pattern

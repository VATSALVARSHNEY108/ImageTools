import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import cv2
import io
import os
from utils.image_utils import load_image_from_upload, create_download_button, display_image_comparison


def show_annotation_tools():
    st.title("📝 Image Annotation & Markup")
    st.markdown("Add annotations, shapes, arrows, and markup to images.")

    # Tool selection
    tool_options = [
        "Shape Drawing",
        "Arrow Drawing",
        "Text Annotations",
        "Highlighting Tools",
        "Redaction Tools",
        "Callout Boxes",
        "Measurement Tools",
        "Stamp & Symbols",
        "Freehand Drawing",
        "Multi-layer Annotations"
    ]

    selected_tool = st.selectbox("Select Annotation Tool:", tool_options)
    st.markdown("---")

    if selected_tool == "Shape Drawing":
        shape_drawing()
    elif selected_tool == "Arrow Drawing":
        arrow_drawing()
    elif selected_tool == "Text Annotations":
        text_annotations()
    elif selected_tool == "Highlighting Tools":
        highlighting_tools()
    elif selected_tool == "Redaction Tools":
        redaction_tools()
    elif selected_tool == "Callout Boxes":
        callout_boxes()
    elif selected_tool == "Measurement Tools":
        measurement_tools()
    elif selected_tool == "Stamp & Symbols":
        stamp_symbols()
    elif selected_tool == "Freehand Drawing":
        freehand_drawing()
    elif selected_tool == "Multi-layer Annotations":
        multilayer_annotations()


def shape_drawing():
    st.subheader("Shape Drawing")
    st.write("Add geometric shapes with custom styling")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Shape options
            st.subheader("Shape Settings")
            col1, col2 = st.columns(2)

            with col1:
                shape_type = st.selectbox("Shape Type:", ["Rectangle", "Circle", "Ellipse", "Line", "Polygon"])
                stroke_color = st.color_picker("Stroke Color:", "#FF0000")
                stroke_width = st.slider("Stroke Width:", 1, 20, 3)

            with col2:
                fill_shape = st.checkbox("Fill Shape", value=False)
                if fill_shape:
                    fill_color = st.color_picker("Fill Color:", "#FF000080")
                    fill_opacity = st.slider("Fill Opacity:", 0, 100, 50)

            # Position settings
            st.subheader("Position & Size")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                x1 = st.number_input("X1:", min_value=0, max_value=image.width, value=50)
            with col2:
                y1 = st.number_input("Y1:", min_value=0, max_value=image.height, value=50)
            with col3:
                x2 = st.number_input("X2:", min_value=0, max_value=image.width, value=200)
            with col4:
                y2 = st.number_input("Y2:", min_value=0, max_value=image.height, value=200)

            if shape_type == "Polygon":
                num_points = st.slider("Number of Points:", 3, 10, 5)
                points = []
                st.write("**Polygon Points:**")
                cols = st.columns(2)
                for i in range(num_points):
                    with cols[i % 2]:
                        px = st.number_input(f"Point {i + 1} X:", min_value=0, max_value=image.width, value=50 + i * 30,
                                             key=f"px_{i}")
                        py = st.number_input(f"Point {i + 1} Y:", min_value=0, max_value=image.height,
                                             value=50 + i * 20, key=f"py_{i}")
                        points.append((px, py))

            if st.button("Add Shape"):
                annotated_image = add_shape_annotation(
                    image, shape_type, x1, y1, x2, y2, stroke_color, stroke_width,
                    fill_shape, fill_color if fill_shape else None,
                    fill_opacity if fill_shape else 100,
                    points if shape_type == "Polygon" else None
                )

                display_image_comparison(image, annotated_image, "Original", "With Shape")
                create_download_button(annotated_image, "shape_annotated")


def add_shape_annotation(image, shape_type, x1, y1, x2, y2, stroke_color, stroke_width,
                         fill_shape, fill_color, fill_opacity, points=None):
    """Add shape annotation to image"""
    # Create a copy with RGBA for transparency support
    if image.mode != 'RGBA':
        annotated = image.convert('RGBA')
    else:
        annotated = image.copy()

    # Create overlay for transparency
    overlay = Image.new('RGBA', annotated.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Convert colors
    stroke_rgb = tuple(int(stroke_color[i:i + 2], 16) for i in (1, 3, 5))

    if fill_shape and fill_color:
        fill_rgb = tuple(int(fill_color[i:i + 2], 16) for i in (1, 3, 5))
        fill_rgba = fill_rgb + (int(255 * fill_opacity / 100),)
    else:
        fill_rgba = None

    # Draw shape
    if shape_type == "Rectangle":
        if fill_rgba:
            draw.rectangle([x1, y1, x2, y2], fill=fill_rgba, outline=stroke_rgb, width=stroke_width)
        else:
            draw.rectangle([x1, y1, x2, y2], outline=stroke_rgb, width=stroke_width)

    elif shape_type == "Circle":
        # Make it a perfect circle
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2
        radius = min(abs(x2 - x1), abs(y2 - y1)) // 2
        bbox = [center_x - radius, center_y - radius, center_x + radius, center_y + radius]

        if fill_rgba:
            draw.ellipse(bbox, fill=fill_rgba, outline=stroke_rgb, width=stroke_width)
        else:
            draw.ellipse(bbox, outline=stroke_rgb, width=stroke_width)

    elif shape_type == "Ellipse":
        if fill_rgba:
            draw.ellipse([x1, y1, x2, y2], fill=fill_rgba, outline=stroke_rgb, width=stroke_width)
        else:
            draw.ellipse([x1, y1, x2, y2], outline=stroke_rgb, width=stroke_width)

    elif shape_type == "Line":
        draw.line([x1, y1, x2, y2], fill=stroke_rgb, width=stroke_width)

    elif shape_type == "Polygon" and points:
        if fill_rgba:
            draw.polygon(points, fill=fill_rgba, outline=stroke_rgb)
        else:
            draw.polygon(points, outline=stroke_rgb, width=stroke_width)

    # Composite the overlay
    annotated = Image.alpha_composite(annotated, overlay)
    return annotated.convert('RGB')


def arrow_drawing():
    st.subheader("Arrow Drawing")
    st.write("Add arrows and pointers to highlight areas")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Arrow settings
            st.subheader("Arrow Settings")
            col1, col2 = st.columns(2)

            with col1:
                arrow_style = st.selectbox("Arrow Style:", ["Standard", "Double-headed", "Curved", "Dashed"])
                arrow_color = st.color_picker("Arrow Color:", "#FF0000")
                arrow_width = st.slider("Arrow Width:", 1, 15, 5)

            with col2:
                head_size = st.slider("Arrow Head Size:", 5, 50, 20)
                head_style = st.selectbox("Head Style:", ["Triangle", "Diamond", "Circle"])

            # Position settings
            st.subheader("Arrow Position")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                start_x = st.number_input("Start X:", min_value=0, max_value=image.width, value=100)
            with col2:
                start_y = st.number_input("Start Y:", min_value=0, max_value=image.height, value=100)
            with col3:
                end_x = st.number_input("End X:", min_value=0, max_value=image.width, value=300)
            with col4:
                end_y = st.number_input("End Y:", min_value=0, max_value=image.height, value=200)

            if st.button("Add Arrow"):
                annotated_image = add_arrow_annotation(
                    image, start_x, start_y, end_x, end_y, arrow_color,
                    arrow_width, head_size, arrow_style, head_style
                )

                display_image_comparison(image, annotated_image, "Original", "With Arrow")
                create_download_button(annotated_image, "arrow_annotated")


def add_arrow_annotation(image, start_x, start_y, end_x, end_y, color, width, head_size, style, head_style):
    """Add arrow annotation to image"""
    import math

    annotated = image.copy()
    draw = ImageDraw.Draw(annotated)

    # Convert color
    arrow_color = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))

    # Calculate arrow angle and head points
    angle = math.atan2(end_y - start_y, end_x - start_x)
    head_angle = math.pi / 6  # 30 degrees

    # Draw arrow line
    if style == "Dashed":
        # Draw dashed line
        line_length = math.sqrt((end_x - start_x) ** 2 + (end_y - start_y) ** 2)
        dash_length = 10
        num_dashes = int(line_length / (dash_length * 2))

        for i in range(num_dashes):
            dash_start_x = start_x + (end_x - start_x) * (i * 2 * dash_length) / line_length
            dash_start_y = start_y + (end_y - start_y) * (i * 2 * dash_length) / line_length
            dash_end_x = start_x + (end_x - start_x) * ((i * 2 + 1) * dash_length) / line_length
            dash_end_y = start_y + (end_y - start_y) * ((i * 2 + 1) * dash_length) / line_length

            draw.line([dash_start_x, dash_start_y, dash_end_x, dash_end_y], fill=arrow_color, width=width)

    elif style == "Curved":
        # Draw curved arrow (simplified bezier curve)
        mid_x = (start_x + end_x) / 2
        mid_y = (start_y + end_y) / 2
        # Offset perpendicular to line
        perp_angle = angle + math.pi / 2
        curve_offset = 30
        control_x = mid_x + curve_offset * math.cos(perp_angle)
        control_y = mid_y + curve_offset * math.sin(perp_angle)

        # Draw multiple line segments to approximate curve
        segments = 20
        prev_x, prev_y = start_x, start_y

        for i in range(1, segments + 1):
            t = i / segments
            # Quadratic bezier curve
            curr_x = (1 - t) ** 2 * start_x + 2 * (1 - t) * t * control_x + t ** 2 * end_x
            curr_y = (1 - t) ** 2 * start_y + 2 * (1 - t) * t * control_y + t ** 2 * end_y

            draw.line([prev_x, prev_y, curr_x, curr_y], fill=arrow_color, width=width)
            prev_x, prev_y = curr_x, curr_y

        # Recalculate angle for head
        angle = math.atan2(end_y - control_y, end_x - control_x)

    else:
        # Standard straight line
        draw.line([start_x, start_y, end_x, end_y], fill=arrow_color, width=width)

    # Draw arrow head
    if head_style == "Triangle":
        head_x1 = end_x - head_size * math.cos(angle - head_angle)
        head_y1 = end_y - head_size * math.sin(angle - head_angle)
        head_x2 = end_x - head_size * math.cos(angle + head_angle)
        head_y2 = end_y - head_size * math.sin(angle + head_angle)

        draw.polygon([(end_x, end_y), (head_x1, head_y1), (head_x2, head_y2)], fill=arrow_color)

    elif head_style == "Diamond":
        head_x1 = end_x - head_size * math.cos(angle)
        head_y1 = end_y - head_size * math.sin(angle)
        head_x2 = end_x - head_size / 2 * math.cos(angle - math.pi / 2)
        head_y2 = end_y - head_size / 2 * math.sin(angle - math.pi / 2)
        head_x3 = end_x - head_size / 2 * math.cos(angle + math.pi / 2)
        head_y3 = end_y - head_size / 2 * math.sin(angle + math.pi / 2)

        draw.polygon([(end_x, end_y), (head_x2, head_y2), (head_x1, head_y1), (head_x3, head_y3)], fill=arrow_color)

    elif head_style == "Circle":
        head_radius = head_size // 2
        draw.ellipse([end_x - head_radius, end_y - head_radius,
                      end_x + head_radius, end_y + head_radius], fill=arrow_color)

    # Draw second head for double-headed arrow
    if style == "Double-headed":
        reverse_angle = angle + math.pi

        if head_style == "Triangle":
            head_x1 = start_x - head_size * math.cos(reverse_angle - head_angle)
            head_y1 = start_y - head_size * math.sin(reverse_angle - head_angle)
            head_x2 = start_x - head_size * math.cos(reverse_angle + head_angle)
            head_y2 = start_y - head_size * math.sin(reverse_angle + head_angle)

            draw.polygon([(start_x, start_y), (head_x1, head_y1), (head_x2, head_y2)], fill=arrow_color)

    return annotated


def text_annotations():
    st.subheader("Text Annotations")
    st.write("Add text labels and annotations to images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Text settings
            st.subheader("Text Settings")
            text_content = st.text_area("Annotation Text:", "Your annotation here")

            col1, col2 = st.columns(2)
            with col1:
                font_size = st.slider("Font Size:", 8, 100, 24)
                text_color = st.color_picker("Text Color:", "#FFFFFF")

            with col2:
                background_enabled = st.checkbox("Text Background", value=True)
                if background_enabled:
                    bg_color = st.color_picker("Background Color:", "#000000")
                    bg_opacity = st.slider("Background Opacity:", 0, 100, 70)

            # Position and styling
            col1, col2 = st.columns(2)
            with col1:
                position_x = st.number_input("X Position:", min_value=0, max_value=image.width, value=50)
                position_y = st.number_input("Y Position:", min_value=0, max_value=image.height, value=50)

            with col2:
                text_align = st.selectbox("Alignment:", ["Left", "Center", "Right"])
                text_style = st.selectbox("Style:", ["Normal", "Bold", "Outlined"])

            # Advanced options
            with st.expander("Advanced Options"):
                rotation_angle = st.slider("Rotation Angle:", -180, 180, 0)
                add_border = st.checkbox("Add Border", value=False)
                if add_border:
                    border_color = st.color_picker("Border Color:", "#FFFFFF")
                    border_width = st.slider("Border Width:", 1, 10, 2)

            if st.button("Add Text Annotation"):
                annotated_image = add_text_annotation(
                    image, text_content, position_x, position_y, font_size, text_color,
                    background_enabled, bg_color if background_enabled else None,
                    bg_opacity if background_enabled else 100, text_align, text_style,
                    rotation_angle, add_border, border_color if add_border else None,
                    border_width if add_border else 0
                )

                display_image_comparison(image, annotated_image, "Original", "With Text")
                create_download_button(annotated_image, "text_annotated")


def add_text_annotation(image, text, x, y, font_size, text_color, bg_enabled, bg_color,
                        bg_opacity, align, style, rotation, border, border_color, border_width):
    """Add text annotation to image"""
    if image.mode != 'RGBA':
        annotated = image.convert('RGBA')
    else:
        annotated = image.copy()

    # Create text layer
    text_layer = Image.new('RGBA', annotated.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(text_layer)

    # Convert colors
    text_rgb = tuple(int(text_color[i:i + 2], 16) for i in (1, 3, 5))

    # Try to load font
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    # Calculate text dimensions
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    # Adjust position based on alignment
    if align == "Center":
        x = x - text_width // 2
    elif align == "Right":
        x = x - text_width

    # Draw background if enabled
    if bg_enabled:
        bg_rgb = tuple(int(bg_color[i:i + 2], 16) for i in (1, 3, 5))
        bg_rgba = bg_rgb + (int(255 * bg_opacity / 100),)

        padding = 5
        bg_bbox = [x - padding, y - padding, x + text_width + padding, y + text_height + padding]
        draw.rectangle(bg_bbox, fill=bg_rgba)

    # Draw border if enabled
    if border:
        border_rgb = tuple(int(border_color[i:i + 2], 16) for i in (1, 3, 5))
        for dx in range(-border_width, border_width + 1):
            for dy in range(-border_width, border_width + 1):
                if dx * dx + dy * dy <= border_width * border_width:
                    draw.text((x + dx, y + dy), text, fill=border_rgb, font=font)

    # Draw main text
    if style == "Outlined":
        # Draw outline
        outline_color = (0, 0, 0) if sum(text_rgb) > 384 else (255, 255, 255)
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx != 0 or dy != 0:
                    draw.text((x + dx, y + dy), text, fill=outline_color, font=font)

    draw.text((x, y), text, fill=text_rgb, font=font)

    # Apply rotation if needed
    if rotation != 0:
        text_layer = text_layer.rotate(rotation, expand=True)
        # Re-composite at original size
        temp = Image.new('RGBA', annotated.size, (0, 0, 0, 0))
        paste_x = (annotated.width - text_layer.width) // 2
        paste_y = (annotated.height - text_layer.height) // 2
        temp.paste(text_layer, (paste_x, paste_y), text_layer)
        text_layer = temp

    # Composite layers
    annotated = Image.alpha_composite(annotated, text_layer)
    return annotated.convert('RGB')


def highlighting_tools():
    st.subheader("Highlighting Tools")
    st.write("Highlight areas with markers and emphasis effects")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Highlight settings
            st.subheader("Highlight Settings")
            col1, col2 = st.columns(2)

            with col1:
                highlight_type = st.selectbox("Highlight Type:", ["Rectangle", "Circle", "Freeform", "Underline"])
                highlight_color = st.color_picker("Highlight Color:", "#FFFF00")
                opacity = st.slider("Opacity:", 10, 90, 50)

            with col2:
                blend_mode = st.selectbox("Blend Mode:", ["Normal", "Multiply", "Screen", "Overlay"])
                edge_style = st.selectbox("Edge Style:", ["Solid", "Dashed", "Dotted"])
                edge_width = st.slider("Edge Width:", 0, 10, 2)

            # Position settings
            st.subheader("Highlight Area")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                x1 = st.number_input("X1:", min_value=0, max_value=image.width, value=50)
            with col2:
                y1 = st.number_input("Y1:", min_value=0, max_value=image.height, value=50)
            with col3:
                x2 = st.number_input("X2:", min_value=0, max_value=image.width, value=250)
            with col4:
                y2 = st.number_input("Y2:", min_value=0, max_value=image.height, value=150)

            if st.button("Add Highlight"):
                highlighted_image = add_highlight_annotation(
                    image, highlight_type, x1, y1, x2, y2, highlight_color,
                    opacity, blend_mode, edge_style, edge_width
                )

                display_image_comparison(image, highlighted_image, "Original", "Highlighted")
                create_download_button(highlighted_image, "highlighted")


def add_highlight_annotation(image, highlight_type, x1, y1, x2, y2, color, opacity, blend_mode, edge_style, edge_width):
    """Add highlight annotation to image"""
    if image.mode != 'RGBA':
        annotated = image.convert('RGBA')
    else:
        annotated = image.copy()

    # Create highlight layer
    highlight_layer = Image.new('RGBA', annotated.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(highlight_layer)

    # Convert color
    highlight_rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    highlight_rgba = highlight_rgb + (int(255 * opacity / 100),)

    # Draw highlight shape
    if highlight_type == "Rectangle":
        draw.rectangle([x1, y1, x2, y2], fill=highlight_rgba)

        # Add edge if specified
        if edge_width > 0:
            edge_color = highlight_rgb + (255,)
            if edge_style == "Dashed":
                # Draw dashed rectangle
                dash_length = 5
                # Top edge
                for x in range(x1, x2, dash_length * 2):
                    draw.line([x, y1, min(x + dash_length, x2), y1], fill=edge_color, width=edge_width)
                # Bottom edge
                for x in range(x1, x2, dash_length * 2):
                    draw.line([x, y2, min(x + dash_length, x2), y2], fill=edge_color, width=edge_width)
                # Left edge
                for y in range(y1, y2, dash_length * 2):
                    draw.line([x1, y, x1, min(y + dash_length, y2)], fill=edge_color, width=edge_width)
                # Right edge
                for y in range(y1, y2, dash_length * 2):
                    draw.line([x2, y, x2, min(y + dash_length, y2)], fill=edge_color, width=edge_width)
            else:
                draw.rectangle([x1, y1, x2, y2], outline=edge_color, width=edge_width)

    elif highlight_type == "Circle":
        draw.ellipse([x1, y1, x2, y2], fill=highlight_rgba)
        if edge_width > 0:
            edge_color = highlight_rgb + (255,)
            draw.ellipse([x1, y1, x2, y2], outline=edge_color, width=edge_width)

    elif highlight_type == "Underline":
        line_y = y2
        line_thickness = max(3, (y2 - y1) // 4)
        draw.rectangle([x1, line_y - line_thickness // 2, x2, line_y + line_thickness // 2], fill=highlight_rgba)

    elif highlight_type == "Freeform":
        # Create a rounded rectangle for freeform effect
        corner_radius = min(20, (x2 - x1) // 4, (y2 - y1) // 4)
        draw.rounded_rectangle([x1, y1, x2, y2], radius=corner_radius, fill=highlight_rgba)

    # Apply blend mode simulation (simplified)
    if blend_mode == "Multiply":
        # Darken effect
        highlight_layer = Image.blend(highlight_layer, Image.new('RGBA', highlight_layer.size, (0, 0, 0, 0)), 0.3)
    elif blend_mode == "Screen":
        # Lighten effect
        highlight_layer = Image.blend(highlight_layer, Image.new('RGBA', highlight_layer.size, (255, 255, 255, 0)), 0.3)

    # Composite layers
    annotated = Image.alpha_composite(annotated, highlight_layer)
    return annotated.convert('RGB')


def redaction_tools():
    st.subheader("Redaction Tools")
    st.write("Redact sensitive information with black bars or blur effects")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Redaction settings
            st.subheader("Redaction Settings")
            col1, col2 = st.columns(2)

            with col1:
                redaction_type = st.selectbox("Redaction Type:", ["Black Bar", "Blur", "Pixelate", "White Out"])
                redaction_strength = st.slider("Redaction Strength:", 1, 20, 10)

            with col2:
                if redaction_type == "Black Bar":
                    bar_color = st.color_picker("Bar Color:", "#000000")
                elif redaction_type == "Blur":
                    blur_radius = st.slider("Blur Radius:", 1.0, 20.0, 5.0)
                elif redaction_type == "Pixelate":
                    pixel_size = st.slider("Pixel Size:", 2, 50, 10)

            # Area selection
            st.subheader("Redaction Area")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                x1 = st.number_input("X1:", min_value=0, max_value=image.width, value=50)
            with col2:
                y1 = st.number_input("Y1:", min_value=0, max_value=image.height, value=50)
            with col3:
                x2 = st.number_input("X2:", min_value=0, max_value=image.width, value=250)
            with col4:
                y2 = st.number_input("Y2:", min_value=0, max_value=image.height, value=100)

            if st.button("Apply Redaction"):
                redacted_image = apply_redaction(
                    image, redaction_type, x1, y1, x2, y2, redaction_strength,
                    bar_color if redaction_type == "Black Bar" else None,
                    blur_radius if redaction_type == "Blur" else None,
                    pixel_size if redaction_type == "Pixelate" else None
                )

                display_image_comparison(image, redacted_image, "Original", "Redacted")
                create_download_button(redacted_image, "redacted")


def apply_redaction(image, redaction_type, x1, y1, x2, y2, strength, bar_color=None, blur_radius=None, pixel_size=None):
    """Apply redaction to specified area"""
    redacted = image.copy()

    # Ensure coordinates are within bounds
    x1, x2 = max(0, min(x1, x2)), min(image.width, max(x1, x2))
    y1, y2 = max(0, min(y1, y2)), min(image.height, max(y1, y2))

    if redaction_type == "Black Bar":
        draw = ImageDraw.Draw(redacted)
        color = tuple(int(bar_color[i:i + 2], 16) for i in (1, 3, 5)) if bar_color else (0, 0, 0)
        draw.rectangle([x1, y1, x2, y2], fill=color)

    elif redaction_type == "White Out":
        draw = ImageDraw.Draw(redacted)
        draw.rectangle([x1, y1, x2, y2], fill=(255, 255, 255))

    elif redaction_type == "Blur":
        from PIL import ImageFilter

        # Extract the region
        region = redacted.crop((x1, y1, x2, y2))

        # Apply blur
        blurred_region = region.filter(ImageFilter.GaussianBlur(radius=blur_radius))

        # Paste back
        redacted.paste(blurred_region, (x1, y1))

    elif redaction_type == "Pixelate":
        # Extract region
        region = redacted.crop((x1, y1, x2, y2))

        # Pixelate by downsampling and upsampling
        small_size = (max(1, region.width // pixel_size), max(1, region.height // pixel_size))
        pixelated = region.resize(small_size, Image.Resampling.NEAREST)
        pixelated = pixelated.resize(region.size, Image.Resampling.NEAREST)

        # Paste back
        redacted.paste(pixelated, (x1, y1))

    return redacted


def callout_boxes():
    st.subheader("Callout Boxes")
    st.write("Add callout boxes with leader lines to highlight specific areas")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Callout settings
            st.subheader("Callout Settings")
            callout_text = st.text_input("Callout Text:", "Important!")

            col1, col2 = st.columns(2)
            with col1:
                box_color = st.color_picker("Box Color:", "#FFFFFF")
                text_color = st.color_picker("Text Color:", "#000000")
                border_color = st.color_picker("Border Color:", "#000000")

            with col2:
                font_size = st.slider("Font Size:", 8, 48, 16)
                border_width = st.slider("Border Width:", 1, 10, 2)
                corner_radius = st.slider("Corner Radius:", 0, 20, 5)

            # Position settings
            st.subheader("Callout Position")
            col1, col2 = st.columns(2)

            with col1:
                st.write("**Target Point (what to point to):**")
                target_x = st.number_input("Target X:", min_value=0, max_value=image.width, value=150)
                target_y = st.number_input("Target Y:", min_value=0, max_value=image.height, value=150)

            with col2:
                st.write("**Callout Box Position:**")
                callout_x = st.number_input("Callout X:", min_value=0, max_value=image.width, value=250)
                callout_y = st.number_input("Callout Y:", min_value=0, max_value=image.height, value=50)

            leader_style = st.selectbox("Leader Line Style:", ["Straight", "Curved", "Stepped"])

            if st.button("Add Callout"):
                callout_image = add_callout_box(
                    image, callout_text, target_x, target_y, callout_x, callout_y,
                    box_color, text_color, border_color, font_size, border_width,
                    corner_radius, leader_style
                )

                display_image_comparison(image, callout_image, "Original", "With Callout")
                create_download_button(callout_image, "callout_annotated")


def add_callout_box(image, text, target_x, target_y, callout_x, callout_y, box_color,
                    text_color, border_color, font_size, border_width, corner_radius, leader_style):
    """Add callout box with leader line"""
    import math

    annotated = image.copy()
    draw = ImageDraw.Draw(annotated)

    # Convert colors
    box_rgb = tuple(int(box_color[i:i + 2], 16) for i in (1, 3, 5))
    text_rgb = tuple(int(text_color[i:i + 2], 16) for i in (1, 3, 5))
    border_rgb = tuple(int(border_color[i:i + 2], 16) for i in (1, 3, 5))

    # Load font
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    # Calculate text dimensions
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    # Add padding
    padding = 10
    box_width = text_width + 2 * padding
    box_height = text_height + 2 * padding

    # Calculate box position (adjust if too close to edges)
    box_x1 = max(0, min(callout_x - box_width // 2, image.width - box_width))
    box_y1 = max(0, min(callout_y - box_height // 2, image.height - box_height))
    box_x2 = box_x1 + box_width
    box_y2 = box_y1 + box_height

    # Draw leader line
    box_center_x = (box_x1 + box_x2) // 2
    box_center_y = (box_y1 + box_y2) // 2

    if leader_style == "Straight":
        draw.line([target_x, target_y, box_center_x, box_center_y], fill=border_rgb, width=2)

    elif leader_style == "Curved":
        # Simple curved line using multiple segments
        segments = 10
        for i in range(segments):
            t = i / segments
            next_t = (i + 1) / segments

            # Quadratic curve
            mid_x = (target_x + box_center_x) / 2
            mid_y = min(target_y, box_center_y) - 30  # Control point above

            x1 = (1 - t) ** 2 * target_x + 2 * (1 - t) * t * mid_x + t ** 2 * box_center_x
            y1 = (1 - t) ** 2 * target_y + 2 * (1 - t) * t * mid_y + t ** 2 * box_center_y
            x2 = (1 - next_t) ** 2 * target_x + 2 * (1 - next_t) * next_t * mid_x + next_t ** 2 * box_center_x
            y2 = (1 - next_t) ** 2 * target_y + 2 * (1 - next_t) * next_t * mid_y + next_t ** 2 * box_center_y

            draw.line([x1, y1, x2, y2], fill=border_rgb, width=2)

    elif leader_style == "Stepped":
        # L-shaped line
        if abs(target_x - box_center_x) > abs(target_y - box_center_y):
            # Horizontal first
            mid_x = (target_x + box_center_x) // 2
            draw.line([target_x, target_y, mid_x, target_y], fill=border_rgb, width=2)
            draw.line([mid_x, target_y, mid_x, box_center_y], fill=border_rgb, width=2)
            draw.line([mid_x, box_center_y, box_center_x, box_center_y], fill=border_rgb, width=2)
        else:
            # Vertical first
            mid_y = (target_y + box_center_y) // 2
            draw.line([target_x, target_y, target_x, mid_y], fill=border_rgb, width=2)
            draw.line([target_x, mid_y, box_center_x, mid_y], fill=border_rgb, width=2)
            draw.line([box_center_x, mid_y, box_center_x, box_center_y], fill=border_rgb, width=2)

    # Draw callout box
    if corner_radius > 0:
        draw.rounded_rectangle([box_x1, box_y1, box_x2, box_y2],
                               radius=corner_radius, fill=box_rgb, outline=border_rgb, width=border_width)
    else:
        draw.rectangle([box_x1, box_y1, box_x2, box_y2],
                       fill=box_rgb, outline=border_rgb, width=border_width)

    # Draw text
    text_x = box_x1 + padding
    text_y = box_y1 + padding
    draw.text((text_x, text_y), text, fill=text_rgb, font=font)

    # Draw pointer dot at target
    dot_radius = 3
    draw.ellipse([target_x - dot_radius, target_y - dot_radius,
                  target_x + dot_radius, target_y + dot_radius], fill=border_rgb)

    return annotated


def measurement_tools():
    st.subheader("Measurement Tools")
    st.write("Add measurement lines and dimension annotations")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Measurement settings
            st.subheader("Measurement Settings")
            col1, col2 = st.columns(2)

            with col1:
                measurement_type = st.selectbox("Measurement Type:", ["Linear", "Area", "Angle", "Radius"])
                unit_type = st.selectbox("Unit:", ["pixels", "cm", "mm", "inches", "custom"])
                if unit_type == "custom":
                    custom_unit = st.text_input("Custom Unit:", "units")

            with col2:
                line_color = st.color_picker("Line Color:", "#FF0000")
                text_color = st.color_picker("Text Color:", "#FF0000")
                show_dimensions = st.checkbox("Show Dimensions", value=True)

            # Measurement points
            st.subheader("Measurement Points")

            if measurement_type == "Linear":
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    x1 = st.number_input("Start X:", min_value=0, max_value=image.width, value=50)
                with col2:
                    y1 = st.number_input("Start Y:", min_value=0, max_value=image.height, value=100)
                with col3:
                    x2 = st.number_input("End X:", min_value=0, max_value=image.width, value=200)
                with col4:
                    y2 = st.number_input("End Y:", min_value=0, max_value=image.height, value=100)

                # Scale factor for real measurements
                if unit_type != "pixels":
                    scale_factor = st.number_input("Scale (pixels per unit):", min_value=0.1, value=1.0, step=0.1)
                else:
                    scale_factor = 1.0

            elif measurement_type == "Area":
                st.write("Define rectangular area:")
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    x1 = st.number_input("X1:", min_value=0, max_value=image.width, value=50)
                with col2:
                    y1 = st.number_input("Y1:", min_value=0, max_value=image.height, value=50)
                with col3:
                    x2 = st.number_input("X2:", min_value=0, max_value=image.width, value=200)
                with col4:
                    y2 = st.number_input("Y2:", min_value=0, max_value=image.height, value=150)

                if unit_type != "pixels":
                    scale_factor = st.number_input("Scale (pixels per unit):", min_value=0.1, value=1.0, step=0.1)
                else:
                    scale_factor = 1.0

            if st.button("Add Measurement"):
                if measurement_type in ["Linear", "Area"]:
                    measured_image = add_measurement_annotation(
                        image, measurement_type, x1, y1, x2, y2, line_color, text_color,
                        show_dimensions, unit_type, custom_unit if unit_type == "custom" else unit_type,
                        scale_factor
                    )

                    display_image_comparison(image, measured_image, "Original", "With Measurements")
                    create_download_button(measured_image, "measured")


def add_measurement_annotation(image, measurement_type, x1, y1, x2, y2, line_color, text_color,
                               show_dimensions, unit_type, unit_name, scale_factor):
    """Add measurement annotation to image"""
    import math

    annotated = image.copy()
    draw = ImageDraw.Draw(annotated)

    # Convert colors
    line_rgb = tuple(int(line_color[i:i + 2], 16) for i in (1, 3, 5))
    text_rgb = tuple(int(text_color[i:i + 2], 16) for i in (1, 3, 5))

    # Load font
    try:
        font = ImageFont.truetype("arial.ttf", 12)
    except:
        font = ImageFont.load_default()

    if measurement_type == "Linear":
        # Draw measurement line
        draw.line([x1, y1, x2, y2], fill=line_rgb, width=2)

        # Draw end caps
        cap_size = 5
        angle = math.atan2(y2 - y1, x2 - x1)
        perp_angle = angle + math.pi / 2

        # Start cap
        cap_x1 = x1 + cap_size * math.cos(perp_angle)
        cap_y1 = y1 + cap_size * math.sin(perp_angle)
        cap_x2 = x1 - cap_size * math.cos(perp_angle)
        cap_y2 = y1 - cap_size * math.sin(perp_angle)
        draw.line([cap_x1, cap_y1, cap_x2, cap_y2], fill=line_rgb, width=2)

        # End cap
        cap_x1 = x2 + cap_size * math.cos(perp_angle)
        cap_y1 = y2 + cap_size * math.sin(perp_angle)
        cap_x2 = x2 - cap_size * math.cos(perp_angle)
        cap_y2 = y2 - cap_size * math.sin(perp_angle)
        draw.line([cap_x1, cap_y1, cap_x2, cap_y2], fill=line_rgb, width=2)

        if show_dimensions:
            # Calculate distance
            pixel_distance = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
            real_distance = pixel_distance / scale_factor

            # Format distance text
            if unit_type == "pixels":
                distance_text = f"{pixel_distance:.1f} px"
            else:
                distance_text = f"{real_distance:.2f} {unit_name}"

            # Position text at midpoint
            mid_x = (x1 + x2) // 2
            mid_y = (y1 + y2) // 2

            # Offset text to avoid line
            offset = 15
            text_x = mid_x + offset * math.cos(perp_angle)
            text_y = mid_y + offset * math.sin(perp_angle)

            # Draw text background
            bbox = draw.textbbox((text_x, text_y), distance_text, font=font)
            draw.rectangle([bbox[0] - 2, bbox[1] - 2, bbox[2] + 2, bbox[3] + 2], fill=(255, 255, 255))

            # Draw text
            draw.text((text_x, text_y), distance_text, fill=text_rgb, font=font)

    elif measurement_type == "Area":
        # Draw rectangle
        draw.rectangle([x1, y1, x2, y2], outline=line_rgb, width=2)

        if show_dimensions:
            # Calculate area
            pixel_width = abs(x2 - x1)
            pixel_height = abs(y2 - y1)
            pixel_area = pixel_width * pixel_height

            real_width = pixel_width / scale_factor
            real_height = pixel_height / scale_factor
            real_area = real_width * real_height

            # Format area text
            if unit_type == "pixels":
                area_text = f"Area: {pixel_area:.0f} px²"
                dim_text = f"{pixel_width:.0f} × {pixel_height:.0f} px"
            else:
                area_text = f"Area: {real_area:.2f} {unit_name}²"
                dim_text = f"{real_width:.2f} × {real_height:.2f} {unit_name}"

            # Position text
            text_x = min(x1, x2) + 5
            text_y = min(y1, y2) + 5

            # Draw text backgrounds
            bbox1 = draw.textbbox((text_x, text_y), dim_text, font=font)
            draw.rectangle([bbox1[0] - 2, bbox1[1] - 2, bbox1[2] + 2, bbox1[3] + 2], fill=(255, 255, 255))
            draw.text((text_x, text_y), dim_text, fill=text_rgb, font=font)

            bbox2 = draw.textbbox((text_x, text_y + 20), area_text, font=font)
            draw.rectangle([bbox2[0] - 2, bbox2[1] - 2, bbox2[2] + 2, bbox2[3] + 2], fill=(255, 255, 255))
            draw.text((text_x, text_y + 20), area_text, fill=text_rgb, font=font)

    return annotated


def stamp_symbols():
    st.subheader("Stamp & Symbols")
    st.write("Add predefined stamps and symbols for common annotations")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Stamp settings
            st.subheader("Stamp Settings")
            col1, col2 = st.columns(2)

            with col1:
                stamp_type = st.selectbox("Stamp Type:", [
                    "APPROVED", "REJECTED", "CONFIDENTIAL", "DRAFT", "URGENT",
                    "Checkmark", "X Mark", "Arrow Up", "Arrow Down", "Star",
                    "Warning", "Info", "Question", "Custom Text"
                ])

                if stamp_type == "Custom Text":
                    custom_text = st.text_input("Custom Text:", "CUSTOM")

            with col2:
                stamp_color = st.color_picker("Stamp Color:", "#FF0000")
                stamp_size = st.slider("Stamp Size:", 20, 200, 60)
                opacity = st.slider("Opacity:", 10, 100, 70)

            # Position settings
            col1, col2 = st.columns(2)
            with col1:
                x_pos = st.number_input("X Position:", min_value=0, max_value=image.width, value=100)
            with col2:
                y_pos = st.number_input("Y Position:", min_value=0, max_value=image.height, value=100)

            # Style options
            stamp_style = st.selectbox("Style:", ["Solid", "Outlined", "Rotated", "Distressed"])
            if stamp_style == "Rotated":
                rotation_angle = st.slider("Rotation Angle:", -45, 45, -15)

            if st.button("Add Stamp"):
                stamped_image = add_stamp_symbol(
                    image, stamp_type, x_pos, y_pos, stamp_color, stamp_size,
                    opacity, stamp_style,
                    rotation_angle if stamp_style == "Rotated" else 0,
                    custom_text if stamp_type == "Custom Text" else None
                )

                display_image_comparison(image, stamped_image, "Original", "With Stamp")
                create_download_button(stamped_image, "stamped")


def add_stamp_symbol(image, stamp_type, x, y, color, size, opacity, style, rotation, custom_text):
    """Add stamp or symbol to image"""
    if image.mode != 'RGBA':
        annotated = image.convert('RGBA')
    else:
        annotated = image.copy()

    # Create stamp layer
    stamp_layer = Image.new('RGBA', annotated.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(stamp_layer)

    # Convert color
    stamp_rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    stamp_rgba = stamp_rgb + (int(255 * opacity / 100),)

    # Load font
    try:
        font_size = max(12, size // 4)
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    if stamp_type in ["APPROVED", "REJECTED", "CONFIDENTIAL", "DRAFT", "URGENT"]:
        # Text stamps
        text = stamp_type

        # Calculate text size
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Draw border/background
        padding = 10
        border_rect = [x - text_width // 2 - padding, y - text_height // 2 - padding,
                       x + text_width // 2 + padding, y + text_height // 2 + padding]

        if style == "Outlined":
            draw.rectangle(border_rect, outline=stamp_rgba, width=3)
        elif style == "Solid":
            draw.rectangle(border_rect, fill=stamp_rgba)
            # Use contrasting text color
            text_color = (255, 255, 255, 255) if sum(stamp_rgb) < 384 else (0, 0, 0, 255)
            stamp_rgba = text_color

        # Draw text
        text_x = x - text_width // 2
        text_y = y - text_height // 2
        draw.text((text_x, text_y), text, fill=stamp_rgba, font=font)

    elif stamp_type == "Custom Text" and custom_text:
        # Custom text stamp
        bbox = draw.textbbox((0, 0), custom_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        padding = 10
        border_rect = [x - text_width // 2 - padding, y - text_height // 2 - padding,
                       x + text_width // 2 + padding, y + text_height // 2 + padding]

        draw.rectangle(border_rect, outline=stamp_rgba, width=3)

        text_x = x - text_width // 2
        text_y = y - text_height // 2
        draw.text((text_x, text_y), custom_text, fill=stamp_rgba, font=font)

    elif stamp_type == "Checkmark":
        # Draw checkmark
        check_size = size // 2
        points = [
            (x - check_size // 2, y),
            (x - check_size // 4, y + check_size // 2),
            (x + check_size // 2, y - check_size // 2)
        ]

        # Draw thick lines for checkmark
        for i in range(len(points) - 1):
            draw.line([points[i], points[i + 1]], fill=stamp_rgba, width=size // 10)

    elif stamp_type == "X Mark":
        # Draw X mark
        half_size = size // 2
        draw.line([x - half_size, y - half_size, x + half_size, y + half_size],
                  fill=stamp_rgba, width=size // 10)
        draw.line([x - half_size, y + half_size, x + half_size, y - half_size],
                  fill=stamp_rgba, width=size // 10)

    elif stamp_type == "Star":
        # Draw 5-pointed star
        import math
        points = []
        for i in range(10):
            angle = i * math.pi / 5
            if i % 2 == 0:
                # Outer point
                px = x + size // 2 * math.cos(angle - math.pi / 2)
                py = y + size // 2 * math.sin(angle - math.pi / 2)
            else:
                # Inner point
                px = x + size // 4 * math.cos(angle - math.pi / 2)
                py = y + size // 4 * math.sin(angle - math.pi / 2)
            points.append((px, py))

        draw.polygon(points, fill=stamp_rgba)

    # Apply rotation if specified
    if rotation != 0:
        # Crop the stamp area, rotate it, and paste back
        crop_size = size + 50  # Extra margin for rotation
        crop_x1 = max(0, x - crop_size // 2)
        crop_y1 = max(0, y - crop_size // 2)
        crop_x2 = min(stamp_layer.width, x + crop_size // 2)
        crop_y2 = min(stamp_layer.height, y + crop_size // 2)

        cropped = stamp_layer.crop((crop_x1, crop_y1, crop_x2, crop_y2))
        rotated = cropped.rotate(rotation, expand=True)

        # Paste rotated stamp back
        paste_x = crop_x1 - (rotated.width - cropped.width) // 2
        paste_y = crop_y1 - (rotated.height - cropped.height) // 2

        # Create new stamp layer and paste rotated stamp
        new_stamp_layer = Image.new('RGBA', annotated.size, (0, 0, 0, 0))
        if paste_x >= 0 and paste_y >= 0:
            new_stamp_layer.paste(rotated, (paste_x, paste_y), rotated)
        stamp_layer = new_stamp_layer

    # Apply distressed effect if requested
    if style == "Distressed":
        # Add some random noise to make it look worn
        import random
        stamp_array = np.array(stamp_layer)
        mask = stamp_array[:, :, 3] > 0  # Areas with content

        # Randomly reduce opacity in some areas
        for _ in range(size):
            rand_x = random.randint(0, stamp_array.shape[1] - 1)
            rand_y = random.randint(0, stamp_array.shape[0] - 1)
            if mask[rand_y, rand_x]:
                stamp_array[rand_y, rand_x, 3] = max(0, stamp_array[rand_y, rand_x, 3] - random.randint(50, 150))

        stamp_layer = Image.fromarray(stamp_array)

    # Composite layers
    annotated = Image.alpha_composite(annotated, stamp_layer)
    return annotated.convert('RGB')


def freehand_drawing():
    st.subheader("Freehand Drawing")
    st.write("Draw freehand lines and sketches (simulated with click points)")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            st.info(
                "In a real application, this would allow interactive drawing. For demonstration, you can specify points to create a drawn line.")

            # Drawing settings
            st.subheader("Drawing Settings")
            col1, col2 = st.columns(2)

            with col1:
                brush_color = st.color_picker("Brush Color:", "#000000")
                brush_size = st.slider("Brush Size:", 1, 20, 5)

            with col2:
                brush_style = st.selectbox("Brush Style:", ["Solid", "Dashed", "Dotted", "Textured"])
                opacity = st.slider("Opacity:", 10, 100, 100)

            # Simplified point input for demonstration
            st.subheader("Draw Path (simplified)")
            num_points = st.slider("Number of Points:", 2, 20, 5)

            points = []
            cols = st.columns(2)
            for i in range(num_points):
                with cols[i % 2]:
                    px = st.number_input(f"Point {i + 1} X:", min_value=0, max_value=image.width,
                                         value=50 + i * 30, key=f"draw_x_{i}")
                    py = st.number_input(f"Point {i + 1} Y:", min_value=0, max_value=image.height,
                                         value=100 + i * 10, key=f"draw_y_{i}")
                    points.append((px, py))

            if st.button("Draw Path"):
                drawn_image = add_freehand_drawing(
                    image, points, brush_color, brush_size, brush_style, opacity
                )

                display_image_comparison(image, drawn_image, "Original", "With Drawing")
                create_download_button(drawn_image, "drawn")


def add_freehand_drawing(image, points, color, size, style, opacity):
    """Add freehand drawing to image"""
    if image.mode != 'RGBA':
        annotated = image.convert('RGBA')
    else:
        annotated = image.copy()

    # Create drawing layer
    draw_layer = Image.new('RGBA', annotated.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(draw_layer)

    # Convert color
    brush_rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    brush_rgba = brush_rgb + (int(255 * opacity / 100),)

    if len(points) < 2:
        return image

    # Draw path
    if style == "Solid":
        # Draw smooth line through points
        for i in range(len(points) - 1):
            draw.line([points[i], points[i + 1]], fill=brush_rgba, width=size)

            # Add circle at each point for smoother appearance
            x, y = points[i]
            radius = size // 2
            draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=brush_rgba)

    elif style == "Dashed":
        # Draw dashed line
        dash_length = size * 2
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]

            # Calculate line segments
            import math
            line_length = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
            if line_length > 0:
                num_dashes = int(line_length / (dash_length * 2))
                for j in range(num_dashes):
                    start_t = (j * 2 * dash_length) / line_length
                    end_t = ((j * 2 + 1) * dash_length) / line_length

                    if end_t > 1:
                        end_t = 1

                    start_x = x1 + (x2 - x1) * start_t
                    start_y = y1 + (y2 - y1) * start_t
                    end_x = x1 + (x2 - x1) * end_t
                    end_y = y1 + (y2 - y1) * end_t

                    draw.line([start_x, start_y, end_x, end_y], fill=brush_rgba, width=size)

    elif style == "Dotted":
        # Draw dotted line
        dot_spacing = size * 3
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]

            import math
            line_length = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
            if line_length > 0:
                num_dots = int(line_length / dot_spacing)
                for j in range(num_dots):
                    t = j / num_dots if num_dots > 1 else 0
                    dot_x = x1 + (x2 - x1) * t
                    dot_y = y1 + (y2 - y1) * t

                    radius = size // 2
                    draw.ellipse([dot_x - radius, dot_y - radius,
                                  dot_x + radius, dot_y + radius], fill=brush_rgba)

    elif style == "Textured":
        # Add texture by drawing multiple slightly offset lines
        for offset in range(-1, 2):
            for i in range(len(points) - 1):
                x1, y1 = points[i][0] + offset, points[i][1] + offset
                x2, y2 = points[i + 1][0] + offset, points[i + 1][1] + offset

                # Vary opacity for texture effect
                texture_alpha = int(255 * opacity / 100 * (0.7 + 0.3 * abs(offset)))
                texture_rgba = brush_rgb + (texture_alpha,)

                draw.line([x1, y1, x2, y2], fill=texture_rgba, width=max(1, size - abs(offset)))

    # Composite layers
    annotated = Image.alpha_composite(annotated, draw_layer)
    return annotated.convert('RGB')


def multilayer_annotations():
    st.subheader("Multi-layer Annotations")
    st.write("Manage multiple annotation layers")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Initialize layers in session state
            if 'annotation_layers' not in st.session_state:
                st.session_state.annotation_layers = []

            st.subheader("Layer Management")

            # Add new layer
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                layer_name = st.text_input("New Layer Name:", f"Layer {len(st.session_state.annotation_layers) + 1}")
            with col2:
                if st.button("Add Layer"):
                    st.session_state.annotation_layers.append({
                        'name': layer_name,
                        'visible': True,
                        'opacity': 100,
                        'annotations': []
                    })
                    st.rerun()
            with col3:
                if st.button("Clear All Layers"):
                    st.session_state.annotation_layers = []
                    st.rerun()

            # Display existing layers
            if st.session_state.annotation_layers:
                st.subheader("Current Layers")

                for i, layer in enumerate(st.session_state.annotation_layers):
                    with st.expander(f"{layer['name']} ({'Visible' if layer['visible'] else 'Hidden'})"):
                        col1, col2, col3 = st.columns([2, 1, 1])

                        with col1:
                            st.session_state.annotation_layers[i]['visible'] = st.checkbox(
                                "Visible", value=layer['visible'], key=f"layer_vis_{i}"
                            )
                            st.session_state.annotation_layers[i]['opacity'] = st.slider(
                                "Opacity:", 0, 100, layer['opacity'], key=f"layer_opacity_{i}"
                            )

                        with col2:
                            if st.button("Move Up", key=f"layer_up_{i}") and i > 0:
                                st.session_state.annotation_layers[i], st.session_state.annotation_layers[i - 1] = \
                                    st.session_state.annotation_layers[i - 1], st.session_state.annotation_layers[i]
                                st.rerun()

                        with col3:
                            if st.button("Delete", key=f"layer_del_{i}"):
                                st.session_state.annotation_layers.pop(i)
                                st.rerun()

                        # Show layer annotations count
                        st.write(f"Annotations: {len(layer.get('annotations', []))}")

                # Quick annotation add (simplified)
                st.subheader("Quick Add Annotation")
                if st.session_state.annotation_layers:
                    target_layer = st.selectbox("Target Layer:",
                                                [layer['name'] for layer in st.session_state.annotation_layers])

                    annotation_type = st.selectbox("Annotation Type:", ["Text", "Rectangle", "Circle"])

                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        ann_x = st.number_input("X:", min_value=0, max_value=image.width, value=100)
                    with col2:
                        ann_y = st.number_input("Y:", min_value=0, max_value=image.height, value=100)
                    with col3:
                        ann_width = st.number_input("Width:", min_value=1, value=100)
                    with col4:
                        ann_height = st.number_input("Height:", min_value=1, value=50)

                    if annotation_type == "Text":
                        ann_text = st.text_input("Text:", "Annotation")

                    ann_color = st.color_picker("Color:", "#FF0000")

                    if st.button("Add to Layer"):
                        # Find target layer
                        layer_idx = next(i for i, layer in enumerate(st.session_state.annotation_layers)
                                         if layer['name'] == target_layer)

                        annotation = {
                            'type': annotation_type,
                            'x': ann_x,
                            'y': ann_y,
                            'width': ann_width,
                            'height': ann_height,
                            'color': ann_color,
                            'text': ann_text if annotation_type == "Text" else None
                        }

                        st.session_state.annotation_layers[layer_idx]['annotations'].append(annotation)
                        st.success(f"Added {annotation_type} to {target_layer}")
                        st.rerun()

                # Render all layers
                if st.button("Render All Layers"):
                    final_image = render_multilayer_annotations(image, st.session_state.annotation_layers)

                    display_image_comparison(image, final_image, "Original", "With All Layers")
                    create_download_button(final_image, "multilayer_annotated")


def render_multilayer_annotations(image, layers):
    """Render all annotation layers onto the image"""
    if image.mode != 'RGBA':
        result = image.convert('RGBA')
    else:
        result = image.copy()

    # Process layers from bottom to top
    for layer in layers:
        if not layer['visible']:
            continue

        # Create layer image
        layer_image = Image.new('RGBA', result.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer_image)

        # Draw all annotations in this layer
        for annotation in layer.get('annotations', []):
            color_rgb = tuple(int(annotation['color'][i:i + 2], 16) for i in (1, 3, 5))
            color_rgba = color_rgb + (255,)

            x, y = annotation['x'], annotation['y']
            w, h = annotation['width'], annotation['height']

            if annotation['type'] == "Rectangle":
                draw.rectangle([x, y, x + w, y + h], outline=color_rgba, width=2)

            elif annotation['type'] == "Circle":
                draw.ellipse([x, y, x + w, y + h], outline=color_rgba, width=2)

            elif annotation['type'] == "Text" and annotation.get('text'):
                try:
                    font = ImageFont.truetype("arial.ttf", 16)
                except:
                    font = ImageFont.load_default()

                draw.text((x, y), annotation['text'], fill=color_rgba, font=font)

        # Apply layer opacity
        if layer['opacity'] < 100:
            alpha = layer_image.split()[-1]
            alpha = alpha.point(lambda p: int(p * layer['opacity'] / 100))
            layer_image.putalpha(alpha)

        # Composite layer
        result = Image.alpha_composite(result, layer_image)

    return result.convert('RGB')

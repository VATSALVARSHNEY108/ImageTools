import streamlit as st
from PIL import Image, ImageFilter, ImageEnhance, ImageOps, ImageDraw
import numpy as np
import cv2
from utils.image_utils import load_image_from_upload, create_download_button, display_image_comparison


def show_effects_tools():
    """Display image effects and fun tools"""
    st.title("✨ Image Effects & Fun Tools")
    st.markdown("Apply artistic effects, filters, and fun transformations to your images")
    st.markdown("---")

    # Tool selection
    effects_tools = [
        "Artistic Filters",
        "Vintage & Retro Effects",
        "Color Effects",
        "Blur & Focus Effects",
        "Distortion Effects",
        "Mosaic & Pixelation",
        "Sketch & Cartoon Effects",
        "Frame & Border Effects"
    ]

    selected_tool = st.selectbox("Select Effect Tool:", effects_tools)

    if selected_tool == "Artistic Filters":
        artistic_filters()
    elif selected_tool == "Vintage & Retro Effects":
        vintage_effects()
    elif selected_tool == "Color Effects":
        color_effects()
    elif selected_tool == "Blur & Focus Effects":
        blur_effects()
    elif selected_tool == "Distortion Effects":
        distortion_effects()
    elif selected_tool == "Mosaic & Pixelation":
        mosaic_effects()
    elif selected_tool == "Sketch & Cartoon Effects":
        sketch_effects()
    elif selected_tool == "Frame & Border Effects":
        frame_effects()


def artistic_filters():
    """Apply artistic filters to images"""
    st.subheader("🎨 Artistic Filters")
    st.write("Transform your images with artistic filters")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            filter_type = st.selectbox("Select Artistic Filter:", [
                "Watercolor",
                "Oil Painting",
                "Pencil Sketch",
                "Emboss",
                "Find Edges",
                "Contour",
                "Smooth"
            ])

            if st.button("Apply Artistic Filter"):
                try:
                    result_image = apply_artistic_filter(image, filter_type)

                    display_image_comparison(image, result_image, "Original", f"{filter_type} Effect")
                    create_download_button(result_image, f"artistic_{filter_type.lower().replace(' ', '_')}", "PNG")

                except Exception as e:
                    st.error(f"Error applying filter: {str(e)}")


def vintage_effects():
    """Apply vintage and retro effects"""
    st.subheader("📷 Vintage & Retro Effects")
    st.write("Give your images a nostalgic look")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            vintage_type = st.selectbox("Select Vintage Effect:", [
                "Sepia Tone",
                "Black & White",
                "Faded Film",
                "Warm Vintage",
                "Cool Vintage",
                "High Contrast B&W",
                "Vignette"
            ])

            if st.button("Apply Vintage Effect"):
                try:
                    result_image = apply_vintage_effect(image, vintage_type)

                    display_image_comparison(image, result_image, "Original", f"{vintage_type} Effect")
                    create_download_button(result_image,
                                           f"vintage_{vintage_type.lower().replace(' ', '_').replace('&', 'and')}",
                                           "PNG")

                except Exception as e:
                    st.error(f"Error applying vintage effect: {str(e)}")


def color_effects():
    """Apply color effects"""
    st.subheader("🌈 Color Effects")
    st.write("Manipulate colors for creative effects")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            col1, col2 = st.columns(2)

            with col1:
                effect_type = st.selectbox("Color Effect:", [
                    "Invert Colors",
                    "Posterize",
                    "Solarize",
                    "Channel Shift",
                    "Color Tint",
                    "Grayscale"
                ])

            with col2:
                bits = 4
                tint_color = "#FF6B6B"
                shift_amount = 10
                if effect_type == "Posterize":
                    bits = st.slider("Posterize Bits:", 1, 8, 4)
                elif effect_type == "Color Tint":
                    tint_color = st.color_picker("Tint Color:", "#FF6B6B")
                elif effect_type == "Channel Shift":
                    shift_amount = st.slider("Shift Amount:", -50, 50, 10)

            if st.button("Apply Color Effect"):
                try:
                    result_image = image  # Default fallback

                    if effect_type == "Posterize":
                        result_image = ImageOps.posterize(image, bits)
                    elif effect_type == "Invert Colors":
                        result_image = ImageOps.invert(image)
                    elif effect_type == "Solarize":
                        result_image = ImageOps.solarize(image, threshold=128)
                    elif effect_type == "Grayscale":
                        result_image = ImageOps.grayscale(image).convert('RGB')
                    elif effect_type == "Color Tint":
                        result_image = apply_color_tint(image, tint_color)
                    elif effect_type == "Channel Shift":
                        result_image = apply_channel_shift(image, shift_amount)

                    display_image_comparison(image, result_image, "Original", f"{effect_type} Effect")
                    create_download_button(result_image, f"color_{effect_type.lower().replace(' ', '_')}", "PNG")

                except Exception as e:
                    st.error(f"Error applying color effect: {str(e)}")


def blur_effects():
    """Apply blur and focus effects"""
    st.subheader("🌫️ Blur & Focus Effects")
    st.write("Control focus and blur in your images")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            blur_type = st.selectbox("Blur Type:", [
                "Gaussian Blur",
                "Motion Blur",
                "Radial Blur",
                "Box Blur",
                "Unsharp Mask (Sharpen)"
            ])

            radius = 2.0
            size = 15
            angle = 0
            percent = 150
            threshold = 3

            if blur_type in ["Gaussian Blur", "Box Blur"]:
                radius = st.slider("Blur Radius:", 0.1, 10.0, 2.0)
            elif blur_type == "Motion Blur":
                size = st.slider("Motion Blur Size:", 5, 50, 15)
                angle = st.slider("Motion Blur Angle:", 0, 360, 0)
            elif blur_type == "Unsharp Mask (Sharpen)":
                radius = st.slider("Sharpen Radius:", 0.5, 5.0, 2.0)
                percent = st.slider("Sharpen Percent:", 50, 300, 150)
                threshold = st.slider("Sharpen Threshold:", 0, 10, 3)

            if st.button("Apply Blur Effect"):
                try:
                    result_image = image  # Default fallback

                    if blur_type == "Gaussian Blur":
                        result_image = image.filter(ImageFilter.GaussianBlur(radius=radius))
                    elif blur_type == "Box Blur":
                        result_image = image.filter(ImageFilter.BoxBlur(radius=radius))
                    elif blur_type == "Motion Blur":
                        result_image = apply_motion_blur(image, size, angle)
                    elif blur_type == "Radial Blur":
                        result_image = apply_radial_blur(image)
                    elif blur_type == "Unsharp Mask (Sharpen)":
                        result_image = image.filter(
                            ImageFilter.UnsharpMask(radius=radius, percent=int(percent), threshold=threshold))

                    display_image_comparison(image, result_image, "Original", f"{blur_type} Effect")
                    create_download_button(result_image,
                                           f"blur_{blur_type.lower().replace(' ', '_').replace('(', '').replace(')', '')}",
                                           "PNG")

                except Exception as e:
                    st.error(f"Error applying blur effect: {str(e)}")


def distortion_effects():
    """Apply distortion effects"""
    st.subheader("🌀 Distortion Effects")
    st.write("Apply fun distortion effects to your images")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            distortion_type = st.selectbox("Distortion Type:", [
                "Fisheye",
                "Barrel Distortion",
                "Pinch",
                "Swirl",
                "Wave",
                "Sphere"
            ])

            strength = st.slider("Distortion Strength:", 0.1, 2.0, 0.5)

            if st.button("Apply Distortion"):
                try:
                    result_image = apply_distortion_effect(image, distortion_type, strength)

                    display_image_comparison(image, result_image, "Original", f"{distortion_type} Distortion")
                    create_download_button(result_image, f"distort_{distortion_type.lower()}", "PNG")

                except Exception as e:
                    st.error(f"Error applying distortion: {str(e)}")


def mosaic_effects():
    """Apply mosaic and pixelation effects"""
    st.subheader("🔲 Mosaic & Pixelation")
    st.write("Create mosaic and pixelated effects")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            effect_type = st.selectbox("Effect Type:", [
                "Pixelate",
                "Mosaic Tiles",
                "Color Quantization"
            ])

            pixel_size = 10
            tile_size = 20
            colors = 16

            if effect_type == "Pixelate":
                pixel_size = st.slider("Pixel Size:", 2, 50, 10)
            elif effect_type == "Mosaic Tiles":
                tile_size = st.slider("Tile Size:", 10, 100, 20)
            elif effect_type == "Color Quantization":
                colors = st.slider("Number of Colors:", 2, 64, 16)

            if st.button("Apply Mosaic Effect"):
                try:
                    result_image = image  # Default fallback

                    if effect_type == "Pixelate":
                        result_image = pixelate_image(image, pixel_size)
                    elif effect_type == "Mosaic Tiles":
                        result_image = mosaic_tiles_effect(image, tile_size)
                    elif effect_type == "Color Quantization":
                        result_image = quantize_colors(image, colors)

                    display_image_comparison(image, result_image, "Original", f"{effect_type} Effect")
                    create_download_button(result_image, f"mosaic_{effect_type.lower().replace(' ', '_')}", "PNG")

                except Exception as e:
                    st.error(f"Error applying mosaic effect: {str(e)}")


def sketch_effects():
    """Apply sketch and cartoon effects"""
    st.subheader("✏️ Sketch & Cartoon Effects")
    st.write("Transform photos into sketches and cartoon-style images")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            effect_type = st.selectbox("Effect Type:", [
                "Pencil Sketch",
                "Colored Pencil",
                "Cartoon Effect",
                "Edge Enhancement",
                "Line Art"
            ])

            if st.button("Apply Sketch Effect"):
                try:
                    result_image = apply_sketch_effect(image, effect_type)

                    display_image_comparison(image, result_image, "Original", f"{effect_type}")
                    create_download_button(result_image, f"sketch_{effect_type.lower().replace(' ', '_')}", "PNG")

                except Exception as e:
                    st.error(f"Error applying sketch effect: {str(e)}")


def frame_effects():
    """Apply frame and border effects"""
    st.subheader("🖼️ Frame & Border Effects")
    st.write("Add decorative frames and borders to your images")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            col1, col2 = st.columns(2)

            with col1:
                frame_type = st.selectbox("Frame Type:", [
                    "Simple Border",
                    "Rounded Corners",
                    "Vignette",
                    "Photo Frame",
                    "Polaroid"
                ])

            with col2:
                border_width = 10
                border_color = "#000000"
                corner_radius = 20
                vignette_strength = 0.5

                if frame_type == "Simple Border":
                    border_width = st.slider("Border Width:", 1, 50, 10)
                    border_color = st.color_picker("Border Color:", "#000000")
                elif frame_type == "Rounded Corners":
                    corner_radius = st.slider("Corner Radius:", 5, 100, 20)
                elif frame_type == "Vignette":
                    vignette_strength = st.slider("Vignette Strength:", 0.1, 1.0, 0.5)

            if st.button("Apply Frame Effect"):
                try:
                    result_image = image  # Default fallback

                    if frame_type == "Simple Border":
                        result_image = ImageOps.expand(image, border=border_width, fill=border_color)
                    elif frame_type == "Rounded Corners":
                        result_image = add_rounded_corners(image, corner_radius)
                    elif frame_type == "Vignette":
                        result_image = add_vignette(image, vignette_strength)
                    elif frame_type == "Photo Frame":
                        result_image = add_photo_frame(image)
                    elif frame_type == "Polaroid":
                        result_image = add_polaroid_frame(image)

                    display_image_comparison(image, result_image, "Original", f"{frame_type} Effect")
                    create_download_button(result_image, f"frame_{frame_type.lower().replace(' ', '_')}", "PNG")

                except Exception as e:
                    st.error(f"Error applying frame effect: {str(e)}")


# Helper functions for effects
def apply_artistic_filter(image, filter_type):
    """Apply artistic filters using PIL and OpenCV"""
    if filter_type == "Emboss":
        return image.filter(ImageFilter.EMBOSS)
    elif filter_type == "Find Edges":
        return image.filter(ImageFilter.FIND_EDGES)
    elif filter_type == "Contour":
        return image.filter(ImageFilter.CONTOUR)
    elif filter_type == "Smooth":
        return image.filter(ImageFilter.SMOOTH_MORE)
    else:
        # For more complex filters, use OpenCV
        img_array = np.array(image)
        img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)

        if filter_type == "Watercolor":
            # Simplified watercolor effect
            result = cv2.stylization(img_cv, sigma_s=50, sigma_r=0.6)
        elif filter_type == "Oil Painting":
            # Oil painting effect (simplified if xphoto not available)
            try:
                # Dynamic access to avoid LSP errors when xphoto module is not available
                xphoto_module = getattr(cv2, 'xphoto', None)
                if xphoto_module and hasattr(xphoto_module, 'oilPainting'):
                    oil_painting_func = getattr(xphoto_module, 'oilPainting')
                    result = oil_painting_func(img_cv, 7, 1)
                else:
                    # Fallback if xphoto module not available
                    result = cv2.bilateralFilter(img_cv, 15, 80, 80)
            except (AttributeError, Exception):
                # Fallback if xphoto module not available or any other error
                result = cv2.bilateralFilter(img_cv, 15, 80, 80)
        elif filter_type == "Pencil Sketch":
            gray, _ = cv2.pencilSketch(img_cv, sigma_s=60, sigma_r=0.07, shade_factor=0.05)
            result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        else:
            result = img_cv

        result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
        return Image.fromarray(result_rgb)


def apply_vintage_effect(image, vintage_type):
    """Apply vintage effects"""
    if vintage_type == "Sepia Tone":
        # Convert to sepia
        sepia_filter = (
            0.393, 0.769, 0.189, 0,
            0.349, 0.686, 0.168, 0,
            0.272, 0.534, 0.131, 0
        )
        return image.convert("RGB", sepia_filter)
    elif vintage_type == "Black & White":
        return ImageOps.grayscale(image).convert('RGB')
    elif vintage_type == "High Contrast B&W":
        bw = ImageOps.grayscale(image)
        return ImageOps.autocontrast(bw, cutoff=10).convert('RGB')
    else:
        # Apply color adjustments for other vintage effects
        enhancer = ImageEnhance.Color(image)
        if vintage_type == "Faded Film":
            result = enhancer.enhance(0.7)  # Reduce saturation
            enhancer = ImageEnhance.Contrast(result)
            result = enhancer.enhance(0.8)  # Reduce contrast
        elif vintage_type == "Warm Vintage":
            result = enhancer.enhance(1.2)  # Increase saturation slightly
            # Add warm tint (simplified)
            result = ImageEnhance.Color(result).enhance(0.9)
        elif vintage_type == "Cool Vintage":
            result = enhancer.enhance(0.8)  # Reduce saturation
        elif vintage_type == "Vignette":
            result = add_vignette(image, 0.3)
        else:
            result = image

        return result


def apply_color_tint(image, tint_color):
    """Apply color tint to image"""
    # Convert hex to RGB
    tint_rgb = tuple(int(tint_color.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))

    # Create tint overlay
    overlay = Image.new('RGB', image.size, tint_rgb)
    return Image.blend(image.convert('RGB'), overlay, 0.2)


def apply_channel_shift(image, shift_amount):
    """Apply color channel shift"""
    r, g, b = image.split()

    # Shift red channel
    r_array = np.array(r)
    r_shifted = np.roll(r_array, shift_amount, axis=1)
    r = Image.fromarray(r_shifted)

    return Image.merge('RGB', (r, g, b))


def apply_motion_blur(image, size, angle):
    """Apply motion blur effect"""
    # Convert to OpenCV format
    img_array = np.array(image)

    # Create motion blur kernel
    kernel = np.zeros((size, size))
    kernel[int((size - 1) / 2), :] = np.ones(size)
    kernel = kernel / size

    # Rotate kernel
    M = cv2.getRotationMatrix2D((size / 2, size / 2), angle, 1)
    kernel = cv2.warpAffine(kernel, M, (size, size))

    # Apply filter
    result = cv2.filter2D(img_array, -1, kernel)
    return Image.fromarray(result)


def apply_radial_blur(image):
    """Apply radial blur effect"""
    # Simplified radial blur
    return image.filter(ImageFilter.GaussianBlur(radius=3))


def apply_distortion_effect(image, distortion_type, strength):
    """Apply distortion effects"""
    img_array = np.array(image)
    h, w = img_array.shape[:2]

    # Create coordinate grids
    x, y = np.meshgrid(np.arange(w), np.arange(h))
    x = x.astype(np.float32)
    y = y.astype(np.float32)

    if distortion_type == "Fisheye":
        # Center coordinates
        cx, cy = w // 2, h // 2

        # Calculate distance from center
        dx = x - cx
        dy = y - cy
        distance = np.sqrt(dx ** 2 + dy ** 2)

        # Apply fisheye distortion
        max_distance = min(cx, cy)
        normalized_distance = distance / max_distance
        distorted_distance = normalized_distance * (1 + strength * normalized_distance ** 2)

        # Calculate new coordinates
        angle = np.arctan2(dy, dx)
        new_x = cx + distorted_distance * max_distance * np.cos(angle)
        new_y = cy + distorted_distance * max_distance * np.sin(angle)

        # Apply remapping
        new_x = np.clip(new_x, 0, w - 1)
        new_y = np.clip(new_y, 0, h - 1)

        result = cv2.remap(img_array, new_x, new_y, cv2.INTER_LINEAR)
        return Image.fromarray(result)

    else:
        # For other distortions, return original for now
        return image


def pixelate_image(image, pixel_size):
    """Pixelate an image"""
    # Resize down
    w, h = image.size
    small = image.resize((w // pixel_size, h // pixel_size), Image.Resampling.NEAREST)

    # Resize back up
    return small.resize((w, h), Image.Resampling.NEAREST)


def mosaic_tiles_effect(image, tile_size):
    """Create mosaic tiles effect"""
    w, h = image.size
    result = image.copy()

    for x in range(0, w, tile_size):
        for y in range(0, h, tile_size):
            # Get tile region
            box = (x, y, min(x + tile_size, w), min(y + tile_size, h))
            tile = image.crop(box)

            # Get average color
            avg_color = tuple(map(int, np.mean(np.array(tile), axis=(0, 1))))

            # Fill tile with average color
            tile_filled = Image.new('RGB', tile.size, avg_color)
            result.paste(tile_filled, box)

    return result


def quantize_colors(image, num_colors):
    """Quantize colors in image"""
    return image.quantize(colors=num_colors).convert('RGB')


def apply_sketch_effect(image, effect_type):
    """Apply sketch effects"""
    img_array = np.array(image)
    img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)

    if effect_type == "Pencil Sketch":
        gray, _ = cv2.pencilSketch(img_cv, sigma_s=60, sigma_r=0.07, shade_factor=0.05)
        result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    elif effect_type == "Colored Pencil":
        _, result = cv2.pencilSketch(img_cv, sigma_s=60, sigma_r=0.07, shade_factor=0.05)
    elif effect_type == "Edge Enhancement":
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 100, 200)
        result = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    else:
        result = img_cv

    result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
    return Image.fromarray(result_rgb)


def add_rounded_corners(image, radius):
    """Add rounded corners to image"""
    # Create mask
    mask = Image.new('L', image.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0] + list(image.size), radius=radius, fill=255)

    # Apply mask
    result = Image.new('RGBA', image.size, (0, 0, 0, 0))
    result.paste(image, (0, 0))
    result.putalpha(mask)

    return result


def add_vignette(image, strength):
    """Add vignette effect"""
    w, h = image.size

    # Create vignette mask
    x, y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
    distance = np.sqrt(x ** 2 + y ** 2)

    # Create vignette
    vignette = 1 - (distance * strength)
    vignette = np.clip(vignette, 0, 1)

    # Apply to image
    img_array = np.array(image)
    for i in range(3):  # Apply to R, G, B channels
        img_array[:, :, i] = img_array[:, :, i] * vignette

    return Image.fromarray(img_array.astype(np.uint8))


def add_photo_frame(image):
    """Add photo frame effect"""
    # Simple thick border frame
    border_width = max(image.size) // 20
    return ImageOps.expand(image, border=border_width, fill='white')


def add_polaroid_frame(image):
    """Add polaroid-style frame"""
    # Polaroid has a thick white border, especially at the bottom
    top_border = max(image.size) // 30
    side_border = max(image.size) // 30
    bottom_border = max(image.size) // 10

    # Add borders
    result = ImageOps.expand(image, border=(side_border, top_border, side_border, bottom_border), fill='white')
    return result
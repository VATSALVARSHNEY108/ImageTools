import streamlit as st
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import numpy as np
import cv2
import io
from utils.image_utils import (
    load_image_from_upload, create_download_button, display_image_comparison,
    resize_image, apply_filter, adjust_brightness, adjust_contrast,
    adjust_saturation, adjust_sharpness, crop_image, rotate_image, flip_image,
    convert_to_grayscale
)


def show_editing_tools():
    st.title("✂️ Image Editing & Retouching Tools")
    st.markdown("Professional image editing and retouching capabilities.")

    # Tool selection
    tool_options = [
        "Basic Adjustments",
        "Crop & Resize",
        "Rotate & Flip",
        "Color Correction",
        "Noise Reduction",
        "Background Removal",
        "Red-eye Removal",
        "Perspective Correction",
        "Object Removal",
        "Healing Brush",
        "Lens Correction"
    ]

    selected_tool = st.selectbox("Select Editing Tool:", tool_options)
    st.markdown("---")

    if selected_tool == "Basic Adjustments":
        basic_adjustments()
    elif selected_tool == "Crop & Resize":
        crop_resize_tool()
    elif selected_tool == "Rotate & Flip":
        rotate_flip_tool()
    elif selected_tool == "Color Correction":
        color_correction_tool()
    elif selected_tool == "Noise Reduction":
        noise_reduction_tool()
    elif selected_tool == "Background Removal":
        background_removal_tool()
    elif selected_tool == "Red-eye Removal":
        red_eye_removal_tool()
    elif selected_tool == "Perspective Correction":
        perspective_correction_tool()
    elif selected_tool == "Object Removal":
        object_removal_tool()
    elif selected_tool == "Healing Brush":
        healing_brush_tool()
    elif selected_tool == "Lens Correction":
        lens_correction_tool()


def basic_adjustments():
    st.subheader("Basic Adjustments")
    st.write("Adjust brightness, contrast, saturation, and sharpness")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            col1, col2 = st.columns([1, 2])

            with col1:
                st.image(image, caption="Original", use_column_width=True)

            with col2:
                # Adjustment sliders
                brightness = st.slider("Brightness", 0.1, 3.0, 1.0, 0.1)
                contrast = st.slider("Contrast", 0.1, 3.0, 1.0, 0.1)
                saturation = st.slider("Saturation", 0.0, 3.0, 1.0, 0.1)
                sharpness = st.slider("Sharpness", 0.0, 3.0, 1.0, 0.1)

                # Apply adjustments in real-time
                processed_image = image.copy()
                processed_image = adjust_brightness(processed_image, brightness)
                processed_image = adjust_contrast(processed_image, contrast)
                processed_image = adjust_saturation(processed_image, saturation)
                processed_image = adjust_sharpness(processed_image, sharpness)

                st.image(processed_image, caption="Adjusted", use_column_width=True)

                # Download button
                if st.button("Apply Adjustments"):
                    create_download_button(processed_image, "adjusted_image")
                    st.success("Adjustments applied successfully!")


def crop_resize_tool():
    st.subheader("Crop & Resize")
    st.write("Crop and resize images with precision")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption=f"Original ({image.width}x{image.height})", use_column_width=True)

            operation = st.radio("Operation:", ["Resize", "Crop"])

            if operation == "Resize":
                st.subheader("Resize Options")

                col1, col2 = st.columns(2)
                with col1:
                    new_width = st.number_input("New Width:", min_value=1, value=image.width)
                    new_height = st.number_input("New Height:", min_value=1, value=image.height)

                with col2:
                    maintain_aspect = st.checkbox("Maintain Aspect Ratio", value=True)
                    resize_method = st.selectbox(
                        "Resize Method:",
                        ["Lanczos (High Quality)", "Bicubic", "Bilinear", "Nearest"]
                    )

                if st.button("Resize Image"):
                    method_map = {
                        "Lanczos (High Quality)": Image.Resampling.LANCZOS,
                        "Bicubic": Image.Resampling.BICUBIC,
                        "Bilinear": Image.Resampling.BILINEAR,
                        "Nearest": Image.Resampling.NEAREST
                    }

                    if maintain_aspect:
                        resized_image = image.copy()
                        resized_image.thumbnail((new_width, new_height), method_map[resize_method])
                    else:
                        resized_image = image.resize((new_width, new_height), method_map[resize_method])

                    display_image_comparison(image, resized_image, "Original", "Resized")
                    create_download_button(resized_image, "resized_image")

            else:  # Crop
                st.subheader("Crop Options")
                st.write("Specify crop boundaries (pixels from edges)")

                col1, col2 = st.columns(2)
                with col1:
                    left = st.number_input("Left:", min_value=0, max_value=image.width - 1, value=0)
                    top = st.number_input("Top:", min_value=0, max_value=image.height - 1, value=0)

                with col2:
                    right = st.number_input("Right:", min_value=left + 1, max_value=image.width, value=image.width)
                    bottom = st.number_input("Bottom:", min_value=top + 1, max_value=image.height, value=image.height)

                # Preview crop area
                crop_width = right - left
                crop_height = bottom - top
                st.write(f"Crop size: {crop_width}x{crop_height} pixels")

                if st.button("Crop Image"):
                    cropped_image = crop_image(image, left, top, right, bottom)

                    display_image_comparison(image, cropped_image, "Original", "Cropped")
                    create_download_button(cropped_image, "cropped_image")


def rotate_flip_tool():
    st.subheader("Rotate & Flip")
    st.write("Rotate and flip images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            operation = st.radio("Operation:", ["Rotate", "Flip"])

            if operation == "Rotate":
                angle = st.slider("Rotation Angle (degrees):", -360, 360, 0, 1)
                fill_color = st.color_picker("Fill Color:", "#FFFFFF")

                if angle != 0:
                    # Convert hex to RGB
                    fill_rgb = tuple(int(fill_color[i:i + 2], 16) for i in (1, 3, 5))
                    rotated_image = image.rotate(angle, expand=True, fillcolor=fill_rgb)

                    display_image_comparison(image, rotated_image, "Original", f"Rotated {angle}°")

                    if st.button("Apply Rotation"):
                        create_download_button(rotated_image, "rotated_image")
                        st.success("Rotation applied successfully!")

            else:  # Flip
                flip_direction = st.selectbox("Flip Direction:", ["Horizontal", "Vertical"])

                if st.button("Flip Image"):
                    flipped_image = flip_image(image, flip_direction.lower())

                    display_image_comparison(image, flipped_image, "Original", f"Flipped {flip_direction}")
                    create_download_button(flipped_image, "flipped_image")


def color_correction_tool():
    st.subheader("Color Correction")
    st.write("Advanced color correction and white balance")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            col1, col2 = st.columns([1, 2])

            with col1:
                st.image(image, caption="Original", use_column_width=True)

            with col2:
                # Color correction options
                st.subheader("Color Balance")

                # RGB adjustments
                red_adjust = st.slider("Red", -100, 100, 0)
                green_adjust = st.slider("Green", -100, 100, 0)
                blue_adjust = st.slider("Blue", -100, 100, 0)

                # Temperature and tint
                temperature = st.slider("Temperature", -100, 100, 0)
                tint = st.slider("Tint", -100, 100, 0)

                # Apply corrections
                if st.button("Apply Color Correction"):
                    corrected_image = apply_color_correction(
                        image, red_adjust, green_adjust, blue_adjust, temperature, tint
                    )

                    st.image(corrected_image, caption="Color Corrected", use_column_width=True)
                    create_download_button(corrected_image, "color_corrected_image")


def apply_color_correction(image, red_adj, green_adj, blue_adj, temperature, tint):
    """Apply color correction to image"""
    # Convert to numpy array
    img_array = np.array(image)

    if len(img_array.shape) == 3:  # RGB image
        # Apply RGB adjustments
        img_array[:, :, 0] = np.clip(img_array[:, :, 0] + red_adj * 2.55, 0, 255)
        img_array[:, :, 1] = np.clip(img_array[:, :, 1] + green_adj * 2.55, 0, 255)
        img_array[:, :, 2] = np.clip(img_array[:, :, 2] + blue_adj * 2.55, 0, 255)

        # Apply temperature and tint adjustments
        if temperature != 0:
            # Warm/cool adjustment
            temp_factor = temperature / 100.0
            if temp_factor > 0:  # Warmer
                img_array[:, :, 0] = np.clip(img_array[:, :, 0] + temp_factor * 20, 0, 255)
                img_array[:, :, 2] = np.clip(img_array[:, :, 2] - temp_factor * 10, 0, 255)
            else:  # Cooler
                img_array[:, :, 0] = np.clip(img_array[:, :, 0] + temp_factor * 10, 0, 255)
                img_array[:, :, 2] = np.clip(img_array[:, :, 2] - temp_factor * 20, 0, 255)

        if tint != 0:
            # Magenta/green adjustment
            tint_factor = tint / 100.0
            img_array[:, :, 1] = np.clip(img_array[:, :, 1] + tint_factor * 15, 0, 255)

    return Image.fromarray(img_array.astype(np.uint8))


def noise_reduction_tool():
    st.subheader("Noise Reduction")
    st.write("Reduce image noise and grain")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            noise_method = st.selectbox(
                "Noise Reduction Method:",
                ["Gaussian Blur", "Bilateral Filter", "Median Filter", "Non-local Means"]
            )

            if noise_method == "Gaussian Blur":
                blur_radius = st.slider("Blur Radius:", 0.1, 5.0, 1.0, 0.1)

                if st.button("Apply Noise Reduction"):
                    denoised = image.filter(ImageFilter.GaussianBlur(blur_radius))
                    display_image_comparison(image, denoised, "Original", "Denoised")
                    create_download_button(denoised, "denoised_image")

            elif noise_method == "Bilateral Filter":
                d = st.slider("Diameter:", 5, 25, 9, 2)
                sigma_color = st.slider("Sigma Color:", 10, 150, 75)
                sigma_space = st.slider("Sigma Space:", 10, 150, 75)

                if st.button("Apply Bilateral Filter"):
                    # Convert PIL to OpenCV format
                    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
                    denoised_cv = cv2.bilateralFilter(img_cv, d, sigma_color, sigma_space)
                    denoised = Image.fromarray(cv2.cvtColor(denoised_cv, cv2.COLOR_BGR2RGB))

                    display_image_comparison(image, denoised, "Original", "Denoised")
                    create_download_button(denoised, "denoised_image")

            elif noise_method == "Median Filter":
                kernel_size = st.slider("Kernel Size:", 3, 15, 5, 2)

                if st.button("Apply Median Filter"):
                    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
                    denoised_cv = cv2.medianBlur(img_cv, kernel_size)
                    denoised = Image.fromarray(cv2.cvtColor(denoised_cv, cv2.COLOR_BGR2RGB))

                    display_image_comparison(image, denoised, "Original", "Denoised")
                    create_download_button(denoised, "denoised_image")

            else:  # Non-local Means
                h = st.slider("Filter Strength:", 3, 20, 10)
                template_window_size = st.slider("Template Window Size:", 3, 11, 7, 2)
                search_window_size = st.slider("Search Window Size:", 5, 25, 21, 2)

                if st.button("Apply Non-local Means"):
                    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
                    denoised_cv = cv2.fastNlMeansDenoisingColored(
                        img_cv, None, h, h, template_window_size, search_window_size
                    )
                    denoised = Image.fromarray(cv2.cvtColor(denoised_cv, cv2.COLOR_BGR2RGB))

                    display_image_comparison(image, denoised, "Original", "Denoised")
                    create_download_button(denoised, "denoised_image")


def background_removal_tool():
    st.subheader("Background Removal")
    st.write("Remove or replace image backgrounds")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            method = st.selectbox("Background Removal Method:", ["Simple Threshold", "GrabCut", "AI-Powered (rembg)"])

            if method == "Simple Threshold":
                st.write("Simple color-based background removal")
                threshold = st.slider("Threshold:", 1, 100, 50)

                if st.button("Remove Background"):
                    # Convert to RGBA
                    rgba_image = image.convert("RGBA")
                    data = np.array(rgba_image)

                    # Simple background removal (assuming white background)
                    rgb = data[:, :, :3]
                    gray = np.mean(rgb, axis=2)
                    mask = gray < (255 - threshold * 2.55)
                    data[:, :, 3] = mask * 255

                    result = Image.fromarray(data, 'RGBA')

                    display_image_comparison(image, result, "Original", "Background Removed")
                    create_download_button(result, "background_removed", "PNG")

            elif method == "GrabCut":
                st.write("GrabCut algorithm for background removal")
                st.info("This is a simplified implementation. Full GrabCut requires user interaction.")

                if st.button("Apply GrabCut"):
                    # Convert PIL to OpenCV
                    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
                    height, width = img_cv.shape[:2]

                    # Create rectangle for foreground (center 80% of image)
                    rect = (int(width * 0.1), int(height * 0.1), int(width * 0.8), int(height * 0.8))

                    # Initialize mask
                    mask = np.zeros((height, width), np.uint8)
                    bgd_model = np.zeros((1, 65), np.float64)
                    fgd_model = np.zeros((1, 65), np.float64)

                    # Apply GrabCut
                    cv2.grabCut(img_cv, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)

                    # Create final mask
                    mask2 = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')

                    # Apply mask
                    result_cv = img_cv * mask2[:, :, np.newaxis]
                    result = Image.fromarray(cv2.cvtColor(result_cv, cv2.COLOR_BGR2RGB))

                    display_image_comparison(image, result, "Original", "GrabCut Result")
                    create_download_button(result, "grabcut_result")

            else:  # AI-Powered
                st.write("AI-powered background removal using rembg")

                if st.button("Remove Background (AI)"):
                    try:
                        # Dynamic import to avoid LSP errors when library is not available
                        import importlib
                        rembg_module = importlib.import_module('rembg')
                        remove_func = getattr(rembg_module, 'remove')

                        # Convert PIL to bytes
                        img_bytes = io.BytesIO()
                        image.save(img_bytes, format='PNG')
                        img_bytes.seek(0)

                        # Remove background
                        result_bytes = remove_func(img_bytes.getvalue())
                        result = Image.open(io.BytesIO(result_bytes))

                        display_image_comparison(image, result, "Original", "AI Background Removed")
                        create_download_button(result, "ai_background_removed", "PNG")

                    except ImportError:
                        st.error(
                            "rembg library is required for AI-powered background removal. This feature is not available.")
                    except Exception as e:
                        st.error(f"Background removal failed: {str(e)}")


def red_eye_removal_tool():
    st.subheader("Red-eye Removal")
    st.write("Remove red-eye effect from photos")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            sensitivity = st.slider("Red-eye Detection Sensitivity:", 1, 10, 5)

            if st.button("Remove Red-eye"):
                corrected_image = remove_red_eye(image, sensitivity)

                display_image_comparison(image, corrected_image, "Original", "Red-eye Corrected")
                create_download_button(corrected_image, "red_eye_corrected")


def remove_red_eye(image, sensitivity):
    """Basic red-eye removal algorithm"""
    img_array = np.array(image)

    if len(img_array.shape) == 3:  # RGB image
        # Find red pixels (high red, low green and blue)
        red_threshold = 255 - (sensitivity * 20)
        other_threshold = sensitivity * 15

        red_mask = (
                (img_array[:, :, 0] > red_threshold) &
                (img_array[:, :, 1] < other_threshold) &
                (img_array[:, :, 2] < other_threshold)
        )

        # Replace red pixels with darker, more natural color
        img_array[red_mask, 0] = img_array[red_mask, 0] * 0.3  # Reduce red
        img_array[red_mask, 1] = img_array[red_mask, 1] * 1.5  # Increase green slightly
        img_array[red_mask, 2] = img_array[red_mask, 2] * 1.2  # Increase blue slightly

        # Ensure values stay within bounds
        img_array = np.clip(img_array, 0, 255)

    return Image.fromarray(img_array.astype(np.uint8))


def perspective_correction_tool():
    st.subheader("Perspective Correction")
    st.write("Correct perspective distortion in images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            st.write("Automatic perspective correction based on edge detection")

            if st.button("Correct Perspective"):
                corrected_image = auto_perspective_correction(image)

                if corrected_image:
                    display_image_comparison(image, corrected_image, "Original", "Perspective Corrected")
                    create_download_button(corrected_image, "perspective_corrected")
                else:
                    st.warning("Could not detect suitable edges for perspective correction.")


def auto_perspective_correction(image):
    """Automatic perspective correction using edge detection"""
    try:
        # Convert to OpenCV format
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)

        # Edge detection
        edges = cv2.Canny(img_cv, 50, 150, apertureSize=3)

        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Find largest rectangular contour
        largest_contour = None
        largest_area = 0

        for contour in contours:
            area = cv2.contourArea(contour)
            if area > largest_area:
                # Approximate contour to polygon
                epsilon = 0.02 * cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, epsilon, True)

                if len(approx) == 4:  # Quadrilateral
                    largest_contour = approx
                    largest_area = area

        if largest_contour is not None:
            # Order points
            pts = largest_contour.reshape(4, 2)

            # Define destination points
            width, height = 500, 400  # Target dimensions
            dst_pts = np.array([
                [0, 0],
                [width, 0],
                [width, height],
                [0, height]
            ], dtype=np.float32)

            # Get perspective transform matrix
            src_pts = pts.astype(np.float32)
            matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)

            # Apply perspective correction
            img_cv_color = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            corrected_cv = cv2.warpPerspective(img_cv_color, matrix, (width, height))
            corrected = Image.fromarray(cv2.cvtColor(corrected_cv, cv2.COLOR_BGR2RGB))

            return corrected

        return None

    except Exception as e:
        st.error(f"Perspective correction failed: {str(e)}")
        return None


def object_removal_tool():
    st.subheader("Object Removal")
    st.write("Remove unwanted objects from images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            st.info(
                "This is a simplified object removal tool. Professional tools require manual selection of areas to remove.")

            removal_method = st.selectbox("Removal Method:", ["Content-Aware Fill", "Clone Stamp"])

            if removal_method == "Content-Aware Fill":
                st.write("Automatic content-aware fill for small objects")
                kernel_size = st.slider("Processing Kernel Size:", 3, 15, 7, 2)

                if st.button("Apply Content-Aware Fill"):
                    processed_image = content_aware_fill(image, kernel_size)

                    display_image_comparison(image, processed_image, "Original", "Objects Removed")
                    create_download_button(processed_image, "objects_removed")

            else:
                st.info("Clone stamp tool would require interactive selection of source and target areas.")


def content_aware_fill(image, kernel_size):
    """Simplified content-aware fill using inpainting"""
    try:
        # Convert to OpenCV format
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # Create a simple mask (this would normally be user-defined)
        height, width = img_cv.shape[:2]
        mask = np.zeros((height, width), np.uint8)

        # For demonstration, create a small mask in the center
        center_x, center_y = width // 2, height // 2
        cv2.circle(mask, (center_x, center_y), 20, 255, -1)

        # Apply inpainting
        result_cv = cv2.inpaint(img_cv, mask, kernel_size, cv2.INPAINT_TELEA)
        result = Image.fromarray(cv2.cvtColor(result_cv, cv2.COLOR_BGR2RGB))

        return result

    except Exception as e:
        st.error(f"Content-aware fill failed: {str(e)}")
        return image


def healing_brush_tool():
    st.subheader("Healing Brush")
    st.write("Heal spots and blemishes in images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            st.info(
                "This demonstrates automatic spot healing. Professional healing tools require manual brush strokes.")

            healing_strength = st.slider("Healing Strength:", 1, 10, 5)

            if st.button("Apply Healing"):
                healed_image = apply_healing(image, healing_strength)

                display_image_comparison(image, healed_image, "Original", "Healed")
                create_download_button(healed_image, "healed_image")


def apply_healing(image, strength):
    """Apply healing effect to image"""
    # Convert to numpy array
    img_array = np.array(image)

    # Apply slight smoothing to reduce spots
    from scipy import ndimage
    smoothed = ndimage.gaussian_filter(img_array, sigma=strength / 5.0)

    # Blend with original
    blend_factor = strength / 20.0
    healed = img_array * (1 - blend_factor) + smoothed * blend_factor

    return Image.fromarray(healed.astype(np.uint8))


def lens_correction_tool():
    st.subheader("Lens Correction")
    st.write("Correct lens distortion and vignetting")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            correction_type = st.selectbox("Correction Type:",
                                           ["Barrel Distortion", "Pincushion Distortion", "Vignetting"])

            if correction_type in ["Barrel Distortion", "Pincushion Distortion"]:
                distortion_factor = st.slider("Correction Strength:", -100, 100, 0)

                if st.button("Apply Lens Correction"):
                    corrected_image = correct_lens_distortion(image, distortion_factor)

                    display_image_comparison(image, corrected_image, "Original", "Lens Corrected")
                    create_download_button(corrected_image, "lens_corrected")

            else:  # Vignetting
                vignette_strength = st.slider("Vignette Correction Strength:", 0, 100, 50)

                if st.button("Correct Vignetting"):
                    corrected_image = correct_vignetting(image, vignette_strength)

                    display_image_comparison(image, corrected_image, "Original", "Vignetting Corrected")
                    create_download_button(corrected_image, "vignetting_corrected")


def correct_lens_distortion(image, factor):
    """Correct lens distortion"""
    if factor == 0:
        return image

    # Convert to OpenCV
    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    height, width = img_cv.shape[:2]

    # Camera matrix (simplified)
    camera_matrix = np.array([
        [width, 0, width / 2],
        [0, height, height / 2],
        [0, 0, 1]
    ], dtype=np.float32)

    # Distortion coefficients
    k1 = factor / 10000.0  # Radial distortion
    dist_coeff = np.array([k1, 0, 0, 0, 0], dtype=np.float32)

    # Undistort image
    corrected_cv = cv2.undistort(img_cv, camera_matrix, dist_coeff)
    corrected = Image.fromarray(cv2.cvtColor(corrected_cv, cv2.COLOR_BGR2RGB))

    return corrected


def correct_vignetting(image, strength):
    """Correct vignetting effect"""
    img_array = np.array(image)
    height, width = img_array.shape[:2]

    # Create vignetting correction mask
    center_x, center_y = width // 2, height // 2
    max_distance = np.sqrt(center_x ** 2 + center_y ** 2)

    y, x = np.ogrid[:height, :width]
    distances = np.sqrt((x - center_x) ** 2 + (y - center_y) ** 2)

    # Normalize distances
    normalized_distances = distances / max_distance

    # Create correction factor
    correction_factor = 1 + (strength / 100.0) * normalized_distances ** 2

    # Apply correction
    if len(img_array.shape) == 3:
        correction_factor = correction_factor[:, :, np.newaxis]

    corrected_array = img_array * correction_factor
    corrected_array = np.clip(corrected_array, 0, 255)

    return Image.fromarray(corrected_array.astype(np.uint8))

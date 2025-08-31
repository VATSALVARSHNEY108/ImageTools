import streamlit as st
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np
import cv2
import os
import io
import zipfile
import json
from utils.image_utils import load_image_from_upload, create_download_button, display_image_comparison
from datetime import datetime


def show_automation_tools():
    st.title("⚡ Image Automation & Batch Tools")
    st.markdown("Automate image processing workflows and batch operations.")

    # Tool selection
    tool_options = [
        "Batch Processing",
        "Bulk Resize & Rename",
        "Auto Enhancement",
        "Workflow Automation",
        "Batch Format Conversion",
        "Auto Color Correction",
        "Batch Watermarking",
        "Smart Organization",
        "Action Recording",
        "Template Processing"
    ]

    selected_tool = st.selectbox("Select Automation Tool:", tool_options)
    st.markdown("---")

    if selected_tool == "Batch Processing":
        batch_processing()
    elif selected_tool == "Bulk Resize & Rename":
        bulk_resize_rename()
    elif selected_tool == "Auto Enhancement":
        auto_enhancement()
    elif selected_tool == "Workflow Automation":
        workflow_automation()
    elif selected_tool == "Batch Format Conversion":
        batch_format_conversion()
    elif selected_tool == "Auto Color Correction":
        auto_color_correction()
    elif selected_tool == "Batch Watermarking":
        batch_watermarking()
    elif selected_tool == "Smart Organization":
        smart_organization()
    elif selected_tool == "Action Recording":
        action_recording()
    elif selected_tool == "Template Processing":
        template_processing()


def batch_processing():
    st.subheader("Batch Processing")
    st.write("Apply multiple operations to a batch of images")

    uploaded_files = st.file_uploader(
        "Choose images for batch processing",
        type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} images")

        # Processing options
        st.subheader("Processing Operations")

        # Resize options
        resize_enabled = st.checkbox("Resize Images")
        if resize_enabled:
            col1, col2 = st.columns(2)
            with col1:
                resize_width = st.number_input("Width:", min_value=1, value=800)
                resize_height = st.number_input("Height:", min_value=1, value=600)
            with col2:
                maintain_aspect = st.checkbox("Maintain Aspect Ratio", value=True)
                resize_method = st.selectbox("Method:", ["Lanczos", "Bicubic", "Bilinear"])

        # Enhancement options
        enhancement_enabled = st.checkbox("Auto Enhancement")
        if enhancement_enabled:
            col1, col2 = st.columns(2)
            with col1:
                brightness_auto = st.checkbox("Auto Brightness", value=True)
                contrast_auto = st.checkbox("Auto Contrast", value=True)
            with col2:
                sharpening_auto = st.checkbox("Auto Sharpening", value=True)
                noise_reduction = st.checkbox("Noise Reduction", value=False)

        # Format options
        format_conversion = st.checkbox("Convert Format")
        if format_conversion:
            output_format = st.selectbox("Output Format:", ["JPEG", "PNG", "WebP"])
            if output_format in ["JPEG", "WebP"]:
                quality = st.slider("Quality:", 1, 100, 85)

        # Naming options
        st.subheader("Output Settings")
        naming_pattern = st.selectbox("Naming Pattern:", [
            "Keep Original Names",
            "Sequential Numbering",
            "Custom Prefix + Number",
            "Date + Time + Number"
        ])

        if naming_pattern == "Custom Prefix + Number":
            custom_prefix = st.text_input("Prefix:", "processed_")

        if st.button("Start Batch Processing"):
            processed_files = []
            progress_bar = st.progress(0)
            status_text = st.empty()

            for i, uploaded_file in enumerate(uploaded_files):
                status_text.text(f"Processing {uploaded_file.name}...")

                try:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        processed_image = image.copy()

                        # Apply resize
                        if resize_enabled:
                            if maintain_aspect:
                                processed_image.thumbnail((resize_width, resize_height), Image.Resampling.LANCZOS)
                            else:
                                method_map = {
                                    "Lanczos": Image.Resampling.LANCZOS,
                                    "Bicubic": Image.Resampling.BICUBIC,
                                    "Bilinear": Image.Resampling.BILINEAR
                                }
                                processed_image = processed_image.resize((resize_width, resize_height),
                                                                         method_map[resize_method])

                        # Apply enhancements
                        if enhancement_enabled:
                            processed_image = apply_auto_enhancements(
                                processed_image, brightness_auto, contrast_auto,
                                sharpening_auto, noise_reduction
                            )

                        # Generate filename
                        if naming_pattern == "Keep Original Names":
                            new_name = uploaded_file.name
                        elif naming_pattern == "Sequential Numbering":
                            ext = "jpg" if format_conversion and output_format == "JPEG" else "png"
                            new_name = f"{i + 1:03d}.{ext}"
                        elif naming_pattern == "Custom Prefix + Number":
                            ext = "jpg" if format_conversion and output_format == "JPEG" else "png"
                            new_name = f"{custom_prefix}{i + 1:03d}.{ext}"
                        else:  # Date + Time + Number
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            ext = "jpg" if format_conversion and output_format == "JPEG" else "png"
                            new_name = f"{timestamp}_{i + 1:03d}.{ext}"

                        # Save processed image
                        img_buffer = io.BytesIO()

                        if format_conversion:
                            save_format = output_format
                            if output_format == "JPEG" and processed_image.mode in ('RGBA', 'LA'):
                                rgb_image = Image.new('RGB', processed_image.size, (255, 255, 255))
                                rgb_image.paste(processed_image, mask=processed_image.split()[
                                    -1] if 'A' in processed_image.mode else None)
                                processed_image = rgb_image

                            if output_format in ["JPEG", "WebP"]:
                                processed_image.save(img_buffer, format=save_format, quality=quality, optimize=True)
                            else:
                                processed_image.save(img_buffer, format=save_format, optimize=True)
                        else:
                            processed_image.save(img_buffer, format="PNG", optimize=True)

                        processed_files.append({
                            'name': new_name,
                            'data': img_buffer.getvalue()
                        })

                except Exception as e:
                    st.error(f"Failed to process {uploaded_file.name}: {str(e)}")

                progress_bar.progress((i + 1) / len(uploaded_files))

            status_text.text("Batch processing completed!")

            if processed_files:
                st.success(f"Successfully processed {len(processed_files)} images!")

                # Create ZIP file
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for file_info in processed_files:
                        zip_file.writestr(file_info['name'], file_info['data'])

                st.download_button(
                    label="Download Processed Images (ZIP)",
                    data=zip_buffer.getvalue(),
                    file_name="batch_processed_images.zip",
                    mime="application/zip"
                )


def apply_auto_enhancements(image, brightness, contrast, sharpening, noise_reduction):
    """Apply automatic enhancements to image"""
    enhanced = image.copy()

    if brightness:
        # Auto brightness adjustment
        img_array = np.array(enhanced.convert('RGB'))
        avg_brightness = np.mean(img_array)
        target_brightness = 128
        brightness_factor = target_brightness / avg_brightness
        brightness_factor = max(0.5, min(2.0, brightness_factor))  # Limit adjustment

        enhancer = ImageEnhance.Brightness(enhanced)
        enhanced = enhancer.enhance(brightness_factor)

    if contrast:
        # Auto contrast enhancement
        enhancer = ImageEnhance.Contrast(enhanced)
        enhanced = enhancer.enhance(1.2)  # Slight contrast boost

    if sharpening:
        # Auto sharpening
        enhancer = ImageEnhance.Sharpness(enhanced)
        enhanced = enhancer.enhance(1.1)  # Slight sharpening

    if noise_reduction:
        # Basic noise reduction using slight blur
        enhanced = enhanced.filter(ImageFilter.GaussianBlur(0.5))

    return enhanced


def bulk_resize_rename():
    st.subheader("Bulk Resize & Rename")
    st.write("Resize and rename multiple images with advanced options")

    uploaded_files = st.file_uploader(
        "Choose images for bulk processing",
        type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} images")

        # Resize settings
        st.subheader("Resize Settings")
        resize_mode = st.selectbox("Resize Mode:", [
            "Fixed Dimensions",
            "Percentage Scale",
            "Fit Within Bounds",
            "Fill Dimensions"
        ])

        col1, col2 = st.columns(2)

        if resize_mode == "Fixed Dimensions":
            with col1:
                new_width = st.number_input("Width:", min_value=1, value=800)
            with col2:
                new_height = st.number_input("Height:", min_value=1, value=600)
            maintain_aspect = st.checkbox("Maintain Aspect Ratio", value=True)

        elif resize_mode == "Percentage Scale":
            scale_percent = st.slider("Scale Percentage:", 10, 500, 100)

        elif resize_mode in ["Fit Within Bounds", "Fill Dimensions"]:
            with col1:
                max_width = st.number_input("Max Width:", min_value=1, value=1920)
            with col2:
                max_height = st.number_input("Max Height:", min_value=1, value=1080)

        # Renaming settings
        st.subheader("Renaming Settings")
        rename_pattern = st.selectbox("Rename Pattern:", [
            "Keep Original",
            "Sequential (001, 002, ...)",
            "Custom Pattern",
            "Date-based",
            "Size-based"
        ])

        if rename_pattern == "Custom Pattern":
            col1, col2 = st.columns(2)
            with col1:
                prefix = st.text_input("Prefix:", "img_")
                suffix = st.text_input("Suffix:", "")
            with col2:
                start_number = st.number_input("Start Number:", min_value=1, value=1)
                number_padding = st.number_input("Number Padding:", min_value=1, value=3)

        # Output format
        output_format = st.selectbox("Output Format:", ["Keep Original", "JPEG", "PNG", "WebP"])
        if output_format in ["JPEG", "WebP"]:
            quality = st.slider("Quality:", 1, 100, 90)

        if st.button("Process Images"):
            processed_files = []
            progress_bar = st.progress(0)

            for i, uploaded_file in enumerate(uploaded_files):
                try:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        # Apply resize
                        if resize_mode == "Fixed Dimensions":
                            if maintain_aspect:
                                image.thumbnail((new_width, new_height), Image.Resampling.LANCZOS)
                            else:
                                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

                        elif resize_mode == "Percentage Scale":
                            new_size = (
                                int(image.width * scale_percent / 100),
                                int(image.height * scale_percent / 100)
                            )
                            image = image.resize(new_size, Image.Resampling.LANCZOS)

                        elif resize_mode == "Fit Within Bounds":
                            image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)

                        elif resize_mode == "Fill Dimensions":
                            # Resize and crop to fill exact dimensions
                            img_ratio = image.width / image.height
                            target_ratio = max_width / max_height

                            if img_ratio > target_ratio:
                                # Image is wider, fit by height
                                new_height = max_height
                                new_width = int(new_height * img_ratio)
                            else:
                                # Image is taller, fit by width
                                new_width = max_width
                                new_height = int(new_width / img_ratio)

                            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

                            # Crop to target size
                            left = (new_width - max_width) // 2
                            top = (new_height - max_height) // 2
                            image = image.crop((left, top, left + max_width, top + max_height))

                        # Generate new filename
                        original_name = os.path.splitext(uploaded_file.name)[0]
                        original_ext = os.path.splitext(uploaded_file.name)[1]

                        if rename_pattern == "Keep Original":
                            new_name = uploaded_file.name
                        elif rename_pattern == "Sequential (001, 002, ...)":
                            ext = get_output_extension(output_format, original_ext)
                            new_name = f"{i + 1:03d}{ext}"
                        elif rename_pattern == "Custom Pattern":
                            ext = get_output_extension(output_format, original_ext)
                            number = str(start_number + i).zfill(number_padding)
                            new_name = f"{prefix}{number}{suffix}{ext}"
                        elif rename_pattern == "Date-based":
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            ext = get_output_extension(output_format, original_ext)
                            new_name = f"{timestamp}_{i + 1:02d}{ext}"
                        else:  # Size-based
                            ext = get_output_extension(output_format, original_ext)
                            new_name = f"{image.width}x{image.height}_{i + 1:02d}{ext}"

                        # Save image
                        img_buffer = io.BytesIO()
                        save_format = get_save_format(output_format, image.format)

                        if save_format == "JPEG" and image.mode in ('RGBA', 'LA'):
                            rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                            rgb_image.paste(image, mask=image.split()[-1] if 'A' in image.mode else None)
                            image = rgb_image

                        if save_format in ["JPEG", "WebP"]:
                            image.save(img_buffer, format=save_format, quality=quality, optimize=True)
                        else:
                            image.save(img_buffer, format=save_format, optimize=True)

                        processed_files.append({
                            'name': new_name,
                            'data': img_buffer.getvalue()
                        })

                except Exception as e:
                    st.error(f"Failed to process {uploaded_file.name}: {str(e)}")

                progress_bar.progress((i + 1) / len(uploaded_files))

            if processed_files:
                st.success(f"Successfully processed {len(processed_files)} images!")

                # Create ZIP file
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for file_info in processed_files:
                        zip_file.writestr(file_info['name'], file_info['data'])

                st.download_button(
                    label="Download Resized & Renamed Images (ZIP)",
                    data=zip_buffer.getvalue(),
                    file_name="bulk_processed_images.zip",
                    mime="application/zip"
                )


def get_output_extension(output_format, original_ext):
    """Get file extension based on output format"""
    if output_format == "Keep Original":
        return original_ext
    elif output_format == "JPEG":
        return ".jpg"
    elif output_format == "PNG":
        return ".png"
    elif output_format == "WebP":
        return ".webp"
    else:
        return original_ext


def get_save_format(output_format, original_format):
    """Get PIL save format"""
    if output_format == "Keep Original":
        return original_format or "PNG"
    else:
        return output_format


def auto_enhancement():
    st.subheader("Auto Enhancement")
    st.write("Automatically enhance images using AI-powered algorithms")

    uploaded_files = st.file_uploader(
        "Choose images for auto enhancement",
        type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} images")

        # Enhancement options
        st.subheader("Enhancement Options")

        col1, col2 = st.columns(2)
        with col1:
            auto_exposure = st.checkbox("Auto Exposure Correction", value=True)
            auto_white_balance = st.checkbox("Auto White Balance", value=True)
            auto_contrast = st.checkbox("Auto Contrast Enhancement", value=True)

        with col2:
            auto_saturation = st.checkbox("Auto Saturation Boost", value=True)
            auto_sharpness = st.checkbox("Auto Sharpness", value=True)
            noise_reduction = st.checkbox("Noise Reduction", value=False)

        # Advanced options
        with st.expander("Advanced Settings"):
            enhancement_strength = st.slider("Enhancement Strength:", 0.5, 2.0, 1.0, 0.1)
            preserve_highlights = st.checkbox("Preserve Highlights", value=True)
            enhance_shadows = st.checkbox("Enhance Shadows", value=True)

        if st.button("Auto Enhance All Images"):
            enhanced_files = []
            progress_bar = st.progress(0)
            status_text = st.empty()

            for i, uploaded_file in enumerate(uploaded_files):
                status_text.text(f"Enhancing {uploaded_file.name}...")

                try:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        enhanced_image = apply_comprehensive_auto_enhancement(
                            image, auto_exposure, auto_white_balance, auto_contrast,
                            auto_saturation, auto_sharpness, noise_reduction,
                            enhancement_strength, preserve_highlights, enhance_shadows
                        )

                        # Save enhanced image
                        img_buffer = io.BytesIO()
                        enhanced_image.save(img_buffer, format="PNG", optimize=True)

                        filename = os.path.splitext(uploaded_file.name)[0]
                        enhanced_files.append({
                            'name': f"{filename}_enhanced.png",
                            'data': img_buffer.getvalue()
                        })

                except Exception as e:
                    st.error(f"Failed to enhance {uploaded_file.name}: {str(e)}")

                progress_bar.progress((i + 1) / len(uploaded_files))

            status_text.text("Auto enhancement completed!")

            if enhanced_files:
                st.success(f"Successfully enhanced {len(enhanced_files)} images!")

                # Create ZIP file
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for file_info in enhanced_files:
                        zip_file.writestr(file_info['name'], file_info['data'])

                st.download_button(
                    label="Download Enhanced Images (ZIP)",
                    data=zip_buffer.getvalue(),
                    file_name="auto_enhanced_images.zip",
                    mime="application/zip"
                )


def apply_comprehensive_auto_enhancement(image, auto_exposure, auto_white_balance, auto_contrast,
                                         auto_saturation, auto_sharpness, noise_reduction,
                                         strength, preserve_highlights, enhance_shadows):
    """Apply comprehensive auto enhancement"""
    enhanced = image.copy()

    # Convert to RGB for processing
    if enhanced.mode != 'RGB':
        enhanced = enhanced.convert('RGB')

    img_array = np.array(enhanced)

    if auto_exposure:
        # Auto exposure correction
        avg_brightness = np.mean(img_array)
        target_brightness = 128
        exposure_factor = (target_brightness / avg_brightness) * strength
        exposure_factor = max(0.5, min(2.0, exposure_factor))

        enhancer = ImageEnhance.Brightness(enhanced)
        enhanced = enhancer.enhance(exposure_factor)

    if auto_contrast:
        # Auto contrast enhancement
        enhancer = ImageEnhance.Contrast(enhanced)
        enhanced = enhancer.enhance(1.0 + (0.3 * strength))

    if auto_saturation:
        # Auto saturation boost
        enhancer = ImageEnhance.Color(enhanced)
        enhanced = enhancer.enhance(1.0 + (0.2 * strength))

    if auto_sharpness:
        # Auto sharpness
        enhancer = ImageEnhance.Sharpness(enhanced)
        enhanced = enhancer.enhance(1.0 + (0.2 * strength))

    if auto_white_balance:
        # Simple white balance correction
        enhanced = apply_auto_white_balance(enhanced, strength)

    if noise_reduction:
        # Apply noise reduction
        enhanced = enhanced.filter(ImageFilter.GaussianBlur(0.5))

    if enhance_shadows or preserve_highlights:
        # Advanced shadow/highlight enhancement
        enhanced = apply_shadow_highlight_enhancement(enhanced, enhance_shadows, preserve_highlights, strength)

    return enhanced


def apply_auto_white_balance(image, strength):
    """Apply automatic white balance correction"""
    img_array = np.array(image).astype(float)

    # Calculate average color channels
    avg_r = np.mean(img_array[:, :, 0])
    avg_g = np.mean(img_array[:, :, 1])
    avg_b = np.mean(img_array[:, :, 2])

    # Calculate gray world assumption correction
    gray_world = (avg_r + avg_g + avg_b) / 3

    # Apply correction factors
    r_factor = gray_world / avg_r if avg_r > 0 else 1.0
    g_factor = gray_world / avg_g if avg_g > 0 else 1.0
    b_factor = gray_world / avg_b if avg_b > 0 else 1.0

    # Blend with original based on strength
    r_factor = 1.0 + (r_factor - 1.0) * strength * 0.5
    g_factor = 1.0 + (g_factor - 1.0) * strength * 0.5
    b_factor = 1.0 + (b_factor - 1.0) * strength * 0.5

    # Apply factors
    img_array[:, :, 0] *= r_factor
    img_array[:, :, 1] *= g_factor
    img_array[:, :, 2] *= b_factor

    # Clip values
    img_array = np.clip(img_array, 0, 255)

    return Image.fromarray(img_array.astype(np.uint8))


def apply_shadow_highlight_enhancement(image, enhance_shadows, preserve_highlights, strength):
    """Apply shadow and highlight enhancement"""
    img_array = np.array(image).astype(float) / 255.0

    if enhance_shadows:
        # Enhance shadows (brighten dark areas)
        shadow_mask = img_array < 0.3
        shadow_enhancement = np.power(img_array, 0.7) * strength * 0.3
        img_array = np.where(shadow_mask, img_array + shadow_enhancement, img_array)

    if preserve_highlights:
        # Preserve highlights (prevent overexposure)
        highlight_mask = img_array > 0.7
        highlight_reduction = (img_array - 0.7) * 0.3 * strength
        img_array = np.where(highlight_mask, img_array - highlight_reduction, img_array)

    # Clip values
    img_array = np.clip(img_array, 0, 1) * 255

    return Image.fromarray(img_array.astype(np.uint8))


def workflow_automation():
    st.subheader("Workflow Automation")
    st.write("Create and execute custom image processing workflows")

    # Workflow builder
    st.subheader("Workflow Builder")

    # Initialize workflow in session state
    if 'workflow_steps' not in st.session_state:
        st.session_state.workflow_steps = []

    # Available operations
    operations = [
        "Resize",
        "Format Conversion",
        "Brightness Adjustment",
        "Contrast Adjustment",
        "Saturation Adjustment",
        "Rotation",
        "Flip",
        "Crop",
        "Blur",
        "Sharpen",
        "Watermark"
    ]

    # Add operation to workflow
    col1, col2 = st.columns([3, 1])
    with col1:
        selected_operation = st.selectbox("Add Operation:", operations)
    with col2:
        if st.button("Add to Workflow"):
            st.session_state.workflow_steps.append({
                'operation': selected_operation,
                'parameters': get_default_parameters(selected_operation)
            })
            st.rerun()

    # Display current workflow
    if st.session_state.workflow_steps:
        st.subheader("Current Workflow")

        for i, step in enumerate(st.session_state.workflow_steps):
            with st.expander(f"Step {i + 1}: {step['operation']}"):
                # Allow editing parameters
                st.session_state.workflow_steps[i]['parameters'] = edit_operation_parameters(
                    step['operation'], step['parameters']
                )

                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button(f"Move Up", key=f"up_{i}") and i > 0:
                        st.session_state.workflow_steps[i], st.session_state.workflow_steps[i - 1] = \
                            st.session_state.workflow_steps[i - 1], st.session_state.workflow_steps[i]
                        st.rerun()

                with col2:
                    if st.button(f"Remove", key=f"remove_{i}"):
                        st.session_state.workflow_steps.pop(i)
                        st.rerun()

        # Clear workflow
        if st.button("Clear Workflow"):
            st.session_state.workflow_steps = []
            st.rerun()

        # Save/Load workflow
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Save Workflow"):
                workflow_json = json.dumps(st.session_state.workflow_steps, indent=2)
                st.download_button(
                    label="Download Workflow JSON",
                    data=workflow_json,
                    file_name="image_workflow.json",
                    mime="application/json"
                )

        with col2:
            uploaded_workflow = st.file_uploader("Load Workflow", type=['json'])
            if uploaded_workflow:
                try:
                    workflow_data = json.load(uploaded_workflow)
                    st.session_state.workflow_steps = workflow_data
                    st.success("Workflow loaded successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to load workflow: {str(e)}")

        # Apply workflow to images
        st.subheader("Apply Workflow")
        uploaded_files = st.file_uploader(
            "Choose images to process with workflow",
            type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
            accept_multiple_files=True
        )

        if uploaded_files and st.button("Execute Workflow"):
            processed_files = []
            progress_bar = st.progress(0)

            for i, uploaded_file in enumerate(uploaded_files):
                try:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        # Apply workflow steps
                        processed_image = execute_workflow(image, st.session_state.workflow_steps)

                        # Save processed image
                        img_buffer = io.BytesIO()
                        processed_image.save(img_buffer, format="PNG", optimize=True)

                        filename = os.path.splitext(uploaded_file.name)[0]
                        processed_files.append({
                            'name': f"{filename}_workflow.png",
                            'data': img_buffer.getvalue()
                        })

                except Exception as e:
                    st.error(f"Failed to process {uploaded_file.name}: {str(e)}")

                progress_bar.progress((i + 1) / len(uploaded_files))

            if processed_files:
                st.success(f"Workflow applied to {len(processed_files)} images!")

                # Create ZIP file
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for file_info in processed_files:
                        zip_file.writestr(file_info['name'], file_info['data'])

                st.download_button(
                    label="Download Workflow Results (ZIP)",
                    data=zip_buffer.getvalue(),
                    file_name="workflow_processed_images.zip",
                    mime="application/zip"
                )


def get_default_parameters(operation):
    """Get default parameters for an operation"""
    defaults = {
        "Resize": {"width": 800, "height": 600, "maintain_aspect": True},
        "Format Conversion": {"format": "JPEG", "quality": 90},
        "Brightness Adjustment": {"factor": 1.0},
        "Contrast Adjustment": {"factor": 1.0},
        "Saturation Adjustment": {"factor": 1.0},
        "Rotation": {"angle": 0},
        "Flip": {"direction": "horizontal"},
        "Crop": {"left": 0, "top": 0, "right": 100, "bottom": 100},
        "Blur": {"radius": 1.0},
        "Sharpen": {"factor": 1.0},
        "Watermark": {"text": "Watermark", "position": "bottom-right", "opacity": 50}
    }
    return defaults.get(operation, {})


def edit_operation_parameters(operation, parameters):
    """Edit parameters for an operation"""
    if operation == "Resize":
        col1, col2 = st.columns(2)
        with col1:
            parameters["width"] = st.number_input("Width:", min_value=1, value=parameters.get("width", 800),
                                                  key=f"width_{operation}")
        with col2:
            parameters["height"] = st.number_input("Height:", min_value=1, value=parameters.get("height", 600),
                                                   key=f"height_{operation}")
        parameters["maintain_aspect"] = st.checkbox("Maintain Aspect Ratio",
                                                    value=parameters.get("maintain_aspect", True),
                                                    key=f"aspect_{operation}")

    elif operation == "Format Conversion":
        parameters["format"] = st.selectbox("Format:", ["JPEG", "PNG", "WebP"],
                                            index=["JPEG", "PNG", "WebP"].index(parameters.get("format", "JPEG")),
                                            key=f"format_{operation}")
        if parameters["format"] in ["JPEG", "WebP"]:
            parameters["quality"] = st.slider("Quality:", 1, 100, parameters.get("quality", 90),
                                              key=f"quality_{operation}")

    elif operation in ["Brightness Adjustment", "Contrast Adjustment", "Saturation Adjustment"]:
        parameters["factor"] = st.slider("Factor:", 0.1, 3.0, parameters.get("factor", 1.0), 0.1,
                                         key=f"factor_{operation}")

    elif operation == "Rotation":
        parameters["angle"] = st.slider("Angle:", -360, 360, parameters.get("angle", 0), key=f"angle_{operation}")

    elif operation == "Flip":
        parameters["direction"] = st.selectbox("Direction:", ["horizontal", "vertical"],
                                               index=["horizontal", "vertical"].index(
                                                   parameters.get("direction", "horizontal")),
                                               key=f"direction_{operation}")

    elif operation == "Crop":
        col1, col2 = st.columns(2)
        with col1:
            parameters["left"] = st.number_input("Left %:", 0, 100, parameters.get("left", 0), key=f"left_{operation}")
            parameters["top"] = st.number_input("Top %:", 0, 100, parameters.get("top", 0), key=f"top_{operation}")
        with col2:
            parameters["right"] = st.number_input("Right %:", 0, 100, parameters.get("right", 100),
                                                  key=f"right_{operation}")
            parameters["bottom"] = st.number_input("Bottom %:", 0, 100, parameters.get("bottom", 100),
                                                   key=f"bottom_{operation}")

    elif operation == "Blur":
        parameters["radius"] = st.slider("Radius:", 0.1, 10.0, parameters.get("radius", 1.0), 0.1,
                                         key=f"radius_{operation}")

    elif operation == "Sharpen":
        parameters["factor"] = st.slider("Factor:", 0.1, 3.0, parameters.get("factor", 1.0), 0.1,
                                         key=f"sharpen_factor_{operation}")

    elif operation == "Watermark":
        parameters["text"] = st.text_input("Text:", parameters.get("text", "Watermark"), key=f"text_{operation}")
        parameters["position"] = st.selectbox("Position:",
                                              ["top-left", "top-right", "bottom-left", "bottom-right", "center"],
                                              index=["top-left", "top-right", "bottom-left", "bottom-right",
                                                     "center"].index(parameters.get("position", "bottom-right")),
                                              key=f"position_{operation}")
        parameters["opacity"] = st.slider("Opacity:", 0, 100, parameters.get("opacity", 50), key=f"opacity_{operation}")

    return parameters


def execute_workflow(image, workflow_steps):
    """Execute workflow steps on an image"""
    processed = image.copy()

    for step in workflow_steps:
        operation = step['operation']
        params = step['parameters']

        try:
            if operation == "Resize":
                if params.get("maintain_aspect", True):
                    processed.thumbnail((params["width"], params["height"]), Image.Resampling.LANCZOS)
                else:
                    processed = processed.resize((params["width"], params["height"]), Image.Resampling.LANCZOS)

            elif operation == "Brightness Adjustment":
                enhancer = ImageEnhance.Brightness(processed)
                processed = enhancer.enhance(params["factor"])

            elif operation == "Contrast Adjustment":
                enhancer = ImageEnhance.Contrast(processed)
                processed = enhancer.enhance(params["factor"])

            elif operation == "Saturation Adjustment":
                enhancer = ImageEnhance.Color(processed)
                processed = enhancer.enhance(params["factor"])

            elif operation == "Rotation":
                processed = processed.rotate(params["angle"], expand=True, fillcolor='white')

            elif operation == "Flip":
                if params["direction"] == "horizontal":
                    processed = processed.transpose(Image.FLIP_LEFT_RIGHT)
                else:
                    processed = processed.transpose(Image.FLIP_TOP_BOTTOM)

            elif operation == "Crop":
                left = int(processed.width * params["left"] / 100)
                top = int(processed.height * params["top"] / 100)
                right = int(processed.width * params["right"] / 100)
                bottom = int(processed.height * params["bottom"] / 100)
                processed = processed.crop((left, top, right, bottom))

            elif operation == "Blur":
                processed = processed.filter(ImageFilter.GaussianBlur(params["radius"]))

            elif operation == "Sharpen":
                enhancer = ImageEnhance.Sharpness(processed)
                processed = enhancer.enhance(params["factor"])

            # Add more operations as needed

        except Exception as e:
            st.warning(f"Failed to apply {operation}: {str(e)}")
            continue

    return processed


def batch_format_conversion():
    st.subheader("Batch Format Conversion")
    st.write("Convert multiple images to different formats simultaneously")

    uploaded_files = st.file_uploader(
        "Choose images for format conversion",
        type=['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'webp'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} images")

        # Show current formats
        format_summary = {}
        for file in uploaded_files:
            ext = os.path.splitext(file.name)[1].lower()
            format_summary[ext] = format_summary.get(ext, 0) + 1

        st.write("**Current formats:**")
        for ext, count in format_summary.items():
            st.write(f"- {ext}: {count} files")

        # Conversion settings
        st.subheader("Conversion Settings")
        target_format = st.selectbox("Target Format:", ["JPEG", "PNG", "WebP", "BMP", "TIFF"])

        # Format-specific options
        if target_format in ["JPEG", "WebP"]:
            quality = st.slider("Quality:", 1, 100, 85)
            progressive = st.checkbox("Progressive", value=True)

        if target_format == "PNG":
            optimize = st.checkbox("Optimize", value=True)

        if target_format == "TIFF":
            compression = st.selectbox("Compression:", ["None", "LZW", "ZIP"])

        # Output naming
        naming_option = st.selectbox("Output Naming:", [
            "Keep Original Names",
            "Add Format Suffix",
            "Sequential Numbering"
        ])

        if st.button("Convert All Images"):
            converted_files = []
            progress_bar = st.progress(0)

            for i, uploaded_file in enumerate(uploaded_files):
                try:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        # Handle format-specific conversions
                        converted_image = image.copy()

                        # Convert to RGB if saving as JPEG
                        if target_format == "JPEG" and converted_image.mode in ('RGBA', 'LA', 'P'):
                            rgb_image = Image.new('RGB', converted_image.size, (255, 255, 255))
                            rgb_image.paste(converted_image,
                                            mask=converted_image.split()[-1] if 'A' in converted_image.mode else None)
                            converted_image = rgb_image

                        # Generate filename
                        original_name = os.path.splitext(uploaded_file.name)[0]

                        if naming_option == "Keep Original Names":
                            new_name = f"{original_name}.{target_format.lower()}"
                        elif naming_option == "Add Format Suffix":
                            new_name = f"{original_name}_{target_format.lower()}.{target_format.lower()}"
                        else:  # Sequential
                            new_name = f"{i + 1:03d}.{target_format.lower()}"

                        # Save with format-specific options
                        img_buffer = io.BytesIO()
                        save_kwargs = {'format': target_format}

                        if target_format in ["JPEG", "WebP"]:
                            save_kwargs.update({
                                'quality': quality,
                                'optimize': True,
                                'progressive': progressive if target_format == "JPEG" else False
                            })
                        elif target_format == "PNG":
                            save_kwargs['optimize'] = optimize
                        elif target_format == "TIFF":
                            if compression != "None":
                                save_kwargs['compression'] = compression.lower()

                        converted_image.save(img_buffer, **save_kwargs)

                        converted_files.append({
                            'name': new_name,
                            'data': img_buffer.getvalue()
                        })

                except Exception as e:
                    st.error(f"Failed to convert {uploaded_file.name}: {str(e)}")

                progress_bar.progress((i + 1) / len(uploaded_files))

            if converted_files:
                st.success(f"Successfully converted {len(converted_files)} images to {target_format}!")

                # Create ZIP file
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for file_info in converted_files:
                        zip_file.writestr(file_info['name'], file_info['data'])

                st.download_button(
                    label=f"Download Converted {target_format} Images (ZIP)",
                    data=zip_buffer.getvalue(),
                    file_name=f"converted_to_{target_format.lower()}.zip",
                    mime="application/zip"
                )


def auto_color_correction():
    st.subheader("Auto Color Correction")
    st.write("Automatically correct colors across multiple images")

    uploaded_files = st.file_uploader(
        "Choose images for color correction",
        type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} images")

        # Color correction options
        st.subheader("Correction Options")

        col1, col2 = st.columns(2)
        with col1:
            white_balance = st.checkbox("Auto White Balance", value=True)
            exposure_correction = st.checkbox("Exposure Correction", value=True)
            contrast_enhancement = st.checkbox("Contrast Enhancement", value=True)

        with col2:
            color_cast_removal = st.checkbox("Color Cast Removal", value=True)
            saturation_boost = st.checkbox("Saturation Boost", value=False)
            shadow_highlight = st.checkbox("Shadow/Highlight Recovery", value=True)

        # Strength settings
        correction_strength = st.slider("Correction Strength:", 0.1, 2.0, 1.0, 0.1)

        if st.button("Apply Auto Color Correction"):
            corrected_files = []
            progress_bar = st.progress(0)

            for i, uploaded_file in enumerate(uploaded_files):
                try:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        corrected_image = apply_auto_color_correction_single(
                            image, white_balance, exposure_correction, contrast_enhancement,
                            color_cast_removal, saturation_boost, shadow_highlight,
                            correction_strength
                        )

                        # Save corrected image
                        img_buffer = io.BytesIO()
                        corrected_image.save(img_buffer, format="PNG", optimize=True)

                        filename = os.path.splitext(uploaded_file.name)[0]
                        corrected_files.append({
                            'name': f"{filename}_color_corrected.png",
                            'data': img_buffer.getvalue()
                        })

                except Exception as e:
                    st.error(f"Failed to correct {uploaded_file.name}: {str(e)}")

                progress_bar.progress((i + 1) / len(uploaded_files))

            if corrected_files:
                st.success(f"Successfully color corrected {len(corrected_files)} images!")

                # Create ZIP file
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for file_info in corrected_files:
                        zip_file.writestr(file_info['name'], file_info['data'])

                st.download_button(
                    label="Download Color Corrected Images (ZIP)",
                    data=zip_buffer.getvalue(),
                    file_name="color_corrected_images.zip",
                    mime="application/zip"
                )


def apply_auto_color_correction_single(image, white_balance, exposure_correction, contrast_enhancement,
                                       color_cast_removal, saturation_boost, shadow_highlight, strength):
    """Apply auto color correction to a single image"""
    corrected = image.convert('RGB')
    img_array = np.array(corrected).astype(float)

    if white_balance:
        # Gray world white balance
        avg_r = np.mean(img_array[:, :, 0])
        avg_g = np.mean(img_array[:, :, 1])
        avg_b = np.mean(img_array[:, :, 2])

        gray_world = (avg_r + avg_g + avg_b) / 3

        if avg_r > 0:
            img_array[:, :, 0] *= (gray_world / avg_r - 1) * strength * 0.3 + 1
        if avg_g > 0:
            img_array[:, :, 1] *= (gray_world / avg_g - 1) * strength * 0.3 + 1
        if avg_b > 0:
            img_array[:, :, 2] *= (gray_world / avg_b - 1) * strength * 0.3 + 1

    if exposure_correction:
        # Auto exposure based on histogram
        hist, bins = np.histogram(img_array.flatten(), bins=256, range=(0, 255))
        # Find the 95th percentile
        cumsum = np.cumsum(hist)
        total_pixels = cumsum[-1]
        p95_idx = np.where(cumsum >= 0.95 * total_pixels)[0][0]

        if p95_idx < 200:  # Image might be underexposed
            exposure_factor = 1.0 + (200 - p95_idx) / 255.0 * strength * 0.5
            img_array *= exposure_factor

    # Clip values
    img_array = np.clip(img_array, 0, 255)
    corrected = Image.fromarray(img_array.astype(np.uint8))

    if contrast_enhancement:
        enhancer = ImageEnhance.Contrast(corrected)
        corrected = enhancer.enhance(1.0 + 0.2 * strength)

    if saturation_boost:
        enhancer = ImageEnhance.Color(corrected)
        corrected = enhancer.enhance(1.0 + 0.15 * strength)

    return corrected


def batch_watermarking():
    st.subheader("Batch Watermarking")
    st.write("Add watermarks to multiple images")

    uploaded_files = st.file_uploader(
        "Choose images for watermarking",
        type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} images")

        # Watermark settings
        st.subheader("Watermark Settings")
        watermark_type = st.selectbox("Watermark Type:", ["Text", "Image"])

        if watermark_type == "Text":
            col1, col2 = st.columns(2)
            with col1:
                watermark_text = st.text_input("Watermark Text:", "© Your Name")
                font_size = st.slider("Font Size:", 10, 100, 24)
            with col2:
                text_color = st.color_picker("Text Color:", "#FFFFFF")
                opacity = st.slider("Opacity:", 0, 100, 70)
        else:
            watermark_image_file = st.file_uploader("Choose watermark image", type=['png'])
            if watermark_image_file:
                watermark_img = load_image_from_upload(watermark_image_file)
                if watermark_img:
                    st.image(watermark_img, caption="Watermark Image", width=200)
                    col1, col2 = st.columns(2)
                    with col1:
                        scale = st.slider("Scale:", 0.1, 1.0, 0.2)
                    with col2:
                        opacity = st.slider("Opacity:", 0, 100, 70)

        # Position settings
        position = st.selectbox("Position:", [
            "Bottom Right", "Bottom Left", "Top Right", "Top Left", "Center"
        ])

        margin = st.slider("Margin (pixels):", 0, 100, 20)

        if st.button("Apply Watermarks"):
            watermarked_files = []
            progress_bar = st.progress(0)

            for i, uploaded_file in enumerate(uploaded_files):
                try:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        if watermark_type == "Text":
                            watermarked_image = add_text_watermark_batch(
                                image, watermark_text, position, font_size,
                                text_color, opacity, margin
                            )
                        else:
                            if 'watermark_img' in locals():
                                watermarked_image = add_image_watermark_batch(
                                    image, watermark_img, position, scale, opacity, margin
                                )
                            else:
                                st.error("Please upload a watermark image")
                                continue

                        # Save watermarked image
                        img_buffer = io.BytesIO()
                        watermarked_image.save(img_buffer, format="PNG", optimize=True)

                        filename = os.path.splitext(uploaded_file.name)[0]
                        watermarked_files.append({
                            'name': f"{filename}_watermarked.png",
                            'data': img_buffer.getvalue()
                        })

                except Exception as e:
                    st.error(f"Failed to watermark {uploaded_file.name}: {str(e)}")

                progress_bar.progress((i + 1) / len(uploaded_files))

            if watermarked_files:
                st.success(f"Successfully watermarked {len(watermarked_files)} images!")

                # Create ZIP file
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for file_info in watermarked_files:
                        zip_file.writestr(file_info['name'], file_info['data'])

                st.download_button(
                    label="Download Watermarked Images (ZIP)",
                    data=zip_buffer.getvalue(),
                    file_name="watermarked_images.zip",
                    mime="application/zip"
                )


def add_text_watermark_batch(image, text, position, font_size, color, opacity, margin):
    """Add text watermark for batch processing"""
    from PIL import ImageDraw, ImageFont

    # Create RGBA version for transparency
    if image.mode != 'RGBA':
        image = image.convert('RGBA')

    # Create watermark layer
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
        x = image.width - text_width - margin
        y = image.height - text_height - margin
    elif position == "Bottom Left":
        x = margin
        y = image.height - text_height - margin
    elif position == "Top Right":
        x = image.width - text_width - margin
        y = margin
    elif position == "Top Left":
        x = margin
        y = margin
    else:  # Center
        x = (image.width - text_width) // 2
        y = (image.height - text_height) // 2

    # Draw text
    draw.text((x, y), text, fill=color_rgba, font=font)

    # Composite
    result = Image.alpha_composite(image, watermark)
    return result.convert('RGB')


def add_image_watermark_batch(image, watermark, position, scale, opacity, margin):
    """Add image watermark for batch processing"""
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

    # Convert main image to RGBA
    if image.mode != 'RGBA':
        image = image.convert('RGBA')

    # Calculate position
    if position == "Bottom Right":
        x = image.width - watermark.width - margin
        y = image.height - watermark.height - margin
    elif position == "Bottom Left":
        x = margin
        y = image.height - watermark.height - margin
    elif position == "Top Right":
        x = image.width - watermark.width - margin
        y = margin
    elif position == "Top Left":
        x = margin
        y = margin
    else:  # Center
        x = (image.width - watermark.width) // 2
        y = (image.height - watermark.height) // 2

    # Paste watermark
    image.paste(watermark, (x, y), watermark)
    return image.convert('RGB')


def smart_organization():
    st.subheader("Smart Organization")
    st.write("Automatically organize images based on content or metadata")

    uploaded_files = st.file_uploader(
        "Choose images to organize",
        type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} images")

        # Organization criteria
        st.subheader("Organization Criteria")
        organization_method = st.selectbox("Organize by:", [
            "Image Dimensions",
            "File Size",
            "Dominant Color",
            "Creation Date",
            "Image Orientation"
        ])

        if st.button("Analyze and Organize"):
            organized_groups = organize_images(uploaded_files, organization_method)

            st.subheader("Organization Results")

            for group_name, files in organized_groups.items():
                st.write(f"**{group_name}** ({len(files)} images)")

                # Create ZIP for this group
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for file_info in files:
                        zip_file.writestr(file_info['name'], file_info['data'])

                st.download_button(
                    label=f"Download {group_name} ({len(files)} images)",
                    data=zip_buffer.getvalue(),
                    file_name=f"{group_name.lower().replace(' ', '_')}_images.zip",
                    mime="application/zip",
                    key=f"download_{group_name}"
                )


def organize_images(uploaded_files, method):
    """Organize images based on specified method"""
    groups = {}

    for uploaded_file in uploaded_files:
        try:
            image = load_image_from_upload(uploaded_file)
            if image:
                # Determine group based on method
                if method == "Image Dimensions":
                    if image.width > 1920 or image.height > 1080:
                        group = "High Resolution"
                    elif image.width > 1280 or image.height > 720:
                        group = "Medium Resolution"
                    else:
                        group = "Low Resolution"

                elif method == "File Size":
                    size = len(uploaded_file.getvalue())
                    if size > 5 * 1024 * 1024:  # 5MB
                        group = "Large Files"
                    elif size > 1 * 1024 * 1024:  # 1MB
                        group = "Medium Files"
                    else:
                        group = "Small Files"

                elif method == "Dominant Color":
                    # Simple dominant color detection
                    img_array = np.array(image.resize((50, 50)))
                    avg_color = np.mean(img_array, axis=(0, 1))

                    if avg_color[0] > avg_color[1] and avg_color[0] > avg_color[2]:
                        group = "Red Dominant"
                    elif avg_color[1] > avg_color[0] and avg_color[1] > avg_color[2]:
                        group = "Green Dominant"
                    elif avg_color[2] > avg_color[0] and avg_color[2] > avg_color[1]:
                        group = "Blue Dominant"
                    else:
                        brightness = np.mean(avg_color)
                        if brightness > 200:
                            group = "Bright Images"
                        elif brightness < 100:
                            group = "Dark Images"
                        else:
                            group = "Medium Brightness"

                elif method == "Image Orientation":
                    aspect_ratio = image.width / image.height
                    if aspect_ratio > 1.3:
                        group = "Landscape"
                    elif aspect_ratio < 0.8:
                        group = "Portrait"
                    else:
                        group = "Square"

                else:  # Creation Date (simplified)
                    group = "Organized Images"

                # Add to group
                if group not in groups:
                    groups[group] = []

                # Save image data
                img_buffer = io.BytesIO()
                image.save(img_buffer, format="PNG", optimize=True)

                groups[group].append({
                    'name': uploaded_file.name,
                    'data': img_buffer.getvalue()
                })

        except Exception as e:
            st.error(f"Failed to analyze {uploaded_file.name}: {str(e)}")

    return groups


def action_recording():
    st.subheader("Action Recording")
    st.write("Record and replay image processing actions")

    st.info(
        "This feature would record user actions in a real application and allow replaying them on new images. For demonstration, this shows the concept.")

    # Sample recorded actions
    sample_actions = [
        {"action": "resize", "parameters": {"width": 800, "height": 600}},
        {"action": "brightness", "parameters": {"factor": 1.2}},
        {"action": "contrast", "parameters": {"factor": 1.1}},
        {"action": "save", "parameters": {"format": "JPEG", "quality": 90}}
    ]

    st.write("**Sample Recorded Action Sequence:**")
    st.json(sample_actions)

    st.code("""
    # Example of how action recording would work:

    class ActionRecorder:
        def __init__(self):
            self.actions = []

        def record_action(self, action_type, parameters):
            self.actions.append({
                'action': action_type,
                'parameters': parameters,
                'timestamp': datetime.now()
            })

        def replay_actions(self, image):
            processed = image.copy()
            for action in self.actions:
                processed = apply_action(processed, action)
            return processed
    """)


def template_processing():
    st.subheader("Template Processing")
    st.write("Apply predefined processing templates to images")

    # Predefined templates
    templates = {
        "Web Optimization": {
            "description": "Optimize images for web use",
            "steps": [
                {"action": "resize", "max_width": 1920, "maintain_aspect": True},
                {"action": "format", "format": "JPEG", "quality": 85},
                {"action": "optimize", "enabled": True}
            ]
        },
        "Social Media": {
            "description": "Prepare images for social media",
            "steps": [
                {"action": "resize", "width": 1080, "height": 1080},
                {"action": "enhancement", "brightness": 1.1, "contrast": 1.1, "saturation": 1.2},
                {"action": "format", "format": "JPEG", "quality": 90}
            ]
        },
        "Print Ready": {
            "description": "Prepare images for high-quality printing",
            "steps": [
                {"action": "enhance", "sharpness": 1.2},
                {"action": "color_correction", "enabled": True},
                {"action": "format", "format": "TIFF", "compression": "lzw"}
            ]
        },
        "Archive": {
            "description": "Create compressed archives",
            "steps": [
                {"action": "resize", "max_dimension": 2048},
                {"action": "format", "format": "JPEG", "quality": 75},
                {"action": "metadata", "strip": True}
            ]
        }
    }

    selected_template = st.selectbox("Choose Template:", list(templates.keys()))

    if selected_template:
        template = templates[selected_template]
        st.write(f"**Description:** {template['description']}")

        st.write("**Processing Steps:**")
        for i, step in enumerate(template['steps'], 1):
            st.write(
                f"{i}. {step['action'].title()}: {', '.join([f'{k}={v}' for k, v in step.items() if k != 'action'])}")

    uploaded_files = st.file_uploader(
        "Choose images to process with template",
        type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
        accept_multiple_files=True
    )

    if uploaded_files and st.button("Apply Template"):
        processed_files = []
        progress_bar = st.progress(0)

        for i, uploaded_file in enumerate(uploaded_files):
            try:
                image = load_image_from_upload(uploaded_file)
                if image:
                    processed_image = apply_template(image, templates[selected_template])

                    # Save processed image
                    img_buffer = io.BytesIO()
                    processed_image.save(img_buffer, format="PNG", optimize=True)

                    filename = os.path.splitext(uploaded_file.name)[0]
                    processed_files.append({
                        'name': f"{filename}_{selected_template.lower().replace(' ', '_')}.png",
                        'data': img_buffer.getvalue()
                    })

            except Exception as e:
                st.error(f"Failed to process {uploaded_file.name}: {str(e)}")

            progress_bar.progress((i + 1) / len(uploaded_files))

        if processed_files:
            st.success(f"Successfully processed {len(processed_files)} images with {selected_template} template!")

            # Create ZIP file
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                for file_info in processed_files:
                    zip_file.writestr(file_info['name'], file_info['data'])

            st.download_button(
                label=f"Download {selected_template} Processed Images (ZIP)",
                data=zip_buffer.getvalue(),
                file_name=f"{selected_template.lower().replace(' ', '_')}_processed.zip",
                mime="application/zip"
            )


def apply_template(image, template):
    """Apply template processing steps to image"""
    processed = image.copy()

    for step in template['steps']:
        action = step['action']

        try:
            if action == "resize":
                if 'max_width' in step:
                    if processed.width > step['max_width']:
                        processed.thumbnail((step['max_width'], processed.height), Image.Resampling.LANCZOS)
                elif 'width' in step and 'height' in step:
                    processed = processed.resize((step['width'], step['height']), Image.Resampling.LANCZOS)
                elif 'max_dimension' in step:
                    max_dim = max(processed.width, processed.height)
                    if max_dim > step['max_dimension']:
                        scale = step['max_dimension'] / max_dim
                        new_size = (int(processed.width * scale), int(processed.height * scale))
                        processed = processed.resize(new_size, Image.Resampling.LANCZOS)

            elif action == "enhancement":
                if 'brightness' in step:
                    enhancer = ImageEnhance.Brightness(processed)
                    processed = enhancer.enhance(step['brightness'])
                if 'contrast' in step:
                    enhancer = ImageEnhance.Contrast(processed)
                    processed = enhancer.enhance(step['contrast'])
                if 'saturation' in step:
                    enhancer = ImageEnhance.Color(processed)
                    processed = enhancer.enhance(step['saturation'])

            elif action == "enhance":
                if 'sharpness' in step:
                    enhancer = ImageEnhance.Sharpness(processed)
                    processed = enhancer.enhance(step['sharpness'])

            # Add more template actions as needed

        except Exception as e:
            st.warning(f"Failed to apply {action}: {str(e)}")
            continue

    return processed

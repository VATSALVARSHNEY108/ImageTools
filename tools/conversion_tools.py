import streamlit as st
from PIL import Image
import io
import os
from utils.image_utils import load_image_from_upload, pil_to_bytes, create_download_button, get_image_info
import zipfile
import tempfile


def show_conversion_tools():
    st.title("🔄 Image Conversion Tools")
    st.markdown("Convert between different image formats and handle specialized conversions.")

    # Tool selection
    tool_options = [
        "Format Converter",
        "Batch Format Converter",
        "Vector to Raster Converter",
        "Multi-page TIFF Handler",
        "Animated GIF Creator",
        "HEIC/HEIF Converter",
        "RAW Image Converter",
        "ICO Generator"
    ]

    selected_tool = st.selectbox("Select Conversion Tool:", tool_options)
    st.markdown("---")

    if selected_tool == "Format Converter":
        format_converter()
    elif selected_tool == "Batch Format Converter":
        batch_format_converter()
    elif selected_tool == "Vector to Raster Converter":
        vector_to_raster_converter()
    elif selected_tool == "Multi-page TIFF Handler":
        multipage_tiff_handler()
    elif selected_tool == "Animated GIF Creator":
        animated_gif_creator()
    elif selected_tool == "HEIC/HEIF Converter":
        heic_converter()
    elif selected_tool == "RAW Image Converter":
        raw_converter()
    elif selected_tool == "ICO Generator":
        ico_generator()


def format_converter():
    st.subheader("Format Converter")
    st.write("Convert images between different formats (JPG, PNG, GIF, BMP, TIFF, WEBP)")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            # Display original image info
            col1, col2 = st.columns([1, 2])

            with col1:
                st.image(image, caption="Original Image", use_column_width=True)

            with col2:
                info = get_image_info(image)
                st.write("**Original Image Information:**")
                for key, value in info.items():
                    st.write(f"- {key.title()}: {value}")

            # Conversion options
            st.subheader("Conversion Options")
            target_format = st.selectbox("Target Format:", ['PNG', 'JPG', 'GIF', 'BMP', 'TIFF', 'WEBP'])

            # Quality settings for lossy formats
            quality = 95
            if target_format in ['JPG', 'WEBP']:
                quality = st.slider("Quality (1-100):", 1, 100, 95)

            if st.button("Convert Image"):
                try:
                    # Handle conversion specifics
                    converted_image = image.copy()

                    # Convert to RGB if saving as JPG
                    if target_format == 'JPG' and converted_image.mode in ('RGBA', 'LA', 'P'):
                        rgb_image = Image.new('RGB', converted_image.size, (255, 255, 255))
                        rgb_image.paste(converted_image,
                                        mask=converted_image.split()[-1] if 'A' in converted_image.mode else None)
                        converted_image = rgb_image

                    # Create download button
                    filename = os.path.splitext(uploaded_file.name)[0]

                    # Save with appropriate quality
                    img_buffer = io.BytesIO()
                    if target_format in ['JPG', 'WEBP']:
                        converted_image.save(img_buffer, format=target_format, quality=quality, optimize=True)
                    else:
                        converted_image.save(img_buffer, format=target_format)

                    img_bytes = img_buffer.getvalue()

                    st.success(f"Image converted to {target_format} successfully!")
                    st.download_button(
                        label=f"Download {target_format}",
                        data=img_bytes,
                        file_name=f"{filename}_converted.{target_format.lower()}",
                        mime=f"image/{target_format.lower()}"
                    )

                except Exception as e:
                    st.error(f"Conversion failed: {str(e)}")


def batch_format_converter():
    st.subheader("Batch Format Converter")
    st.write("Convert multiple images to a different format at once")

    uploaded_files = st.file_uploader(
        "Choose image files",
        type=['jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'webp'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} files")

        target_format = st.selectbox("Target Format:", ['PNG', 'JPG', 'GIF', 'BMP', 'TIFF', 'WEBP'])

        quality = 95
        if target_format in ['JPG', 'WEBP']:
            quality = st.slider("Quality (1-100):", 1, 100, 95)

        if st.button("Convert All Images"):
            converted_files = []
            progress_bar = st.progress(0)

            for i, uploaded_file in enumerate(uploaded_files):
                try:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        # Handle conversion
                        converted_image = image.copy()

                        if target_format == 'JPG' and converted_image.mode in ('RGBA', 'LA', 'P'):
                            rgb_image = Image.new('RGB', converted_image.size, (255, 255, 255))
                            rgb_image.paste(converted_image,
                                            mask=converted_image.split()[-1] if 'A' in converted_image.mode else None)
                            converted_image = rgb_image

                        # Save converted image
                        img_buffer = io.BytesIO()
                        if target_format in ['JPG', 'WEBP']:
                            converted_image.save(img_buffer, format=target_format, quality=quality, optimize=True)
                        else:
                            converted_image.save(img_buffer, format=target_format)

                        filename = os.path.splitext(uploaded_file.name)[0]
                        converted_files.append({
                            'name': f"{filename}_converted.{target_format.lower()}",
                            'data': img_buffer.getvalue()
                        })

                except Exception as e:
                    st.error(f"Failed to convert {uploaded_file.name}: {str(e)}")

                progress_bar.progress((i + 1) / len(uploaded_files))

            if converted_files:
                # Create ZIP file
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for file_info in converted_files:
                        zip_file.writestr(file_info['name'], file_info['data'])

                st.success(f"Converted {len(converted_files)} images successfully!")
                st.download_button(
                    label="Download All Converted Images (ZIP)",
                    data=zip_buffer.getvalue(),
                    file_name=f"converted_images_{target_format.lower()}.zip",
                    mime="application/zip"
                )


def vector_to_raster_converter():
    st.subheader("Vector to Raster Converter")
    st.write("Convert SVG vector images to raster formats")

    uploaded_file = st.file_uploader("Choose an SVG file", type=['svg'])

    if uploaded_file is not None:
        try:
            import cairosvg
            from PIL import Image

            # Read SVG content
            svg_content = uploaded_file.read()

            # Conversion options
            col1, col2 = st.columns(2)
            with col1:
                output_format = st.selectbox("Output Format:", ['PNG', 'JPG', 'TIFF'])
                width = st.number_input("Width (pixels):", min_value=1, value=800)
            with col2:
                height = st.number_input("Height (pixels):", min_value=1, value=600)
                dpi = st.number_input("DPI:", min_value=72, value=300)

            if st.button("Convert SVG"):
                try:
                    # Convert SVG to PNG first
                    png_data = cairosvg.svg2png(
                        bytestring=svg_content,
                        output_width=width,
                        output_height=height,
                        dpi=dpi
                    )

                    # Load as PIL Image
                    image = Image.open(io.BytesIO(png_data))

                    # Convert to target format if needed
                    if output_format == 'JPG':
                        rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                        rgb_image.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                        image = rgb_image

                    # Display result
                    st.image(image, caption="Converted Image", use_column_width=True)

                    # Create download
                    filename = os.path.splitext(uploaded_file.name)[0]
                    create_download_button(image, f"{filename}_raster", output_format)

                except Exception as e:
                    st.error(f"Conversion failed: {str(e)}")

        except ImportError:
            st.error("CairoSVG is required for SVG conversion. This feature is not available.")


def multipage_tiff_handler():
    st.subheader("Multi-page TIFF Handler")
    st.write("Extract pages from multi-page TIFF files or combine images into multi-page TIFF")

    operation = st.radio("Operation:", ["Extract Pages from TIFF", "Create Multi-page TIFF"])

    if operation == "Extract Pages from TIFF":
        uploaded_file = st.file_uploader("Choose a TIFF file", type=['tiff', 'tif'])

        if uploaded_file is not None:
            try:
                image = Image.open(uploaded_file)

                # Check if it's multi-page
                try:
                    page_count = image.n_frames
                    st.write(f"TIFF contains {page_count} pages")

                    if page_count > 1:
                        # Extract options
                        extract_all = st.checkbox("Extract all pages", value=True)

                        page_to_extract = None
                        if not extract_all:
                            page_to_extract = st.selectbox(
                                "Select page to extract:",
                                list(range(1, page_count + 1))
                            )

                        output_format = st.selectbox("Output format for extracted pages:", ['PNG', 'JPG', 'TIFF'])

                        if st.button("Extract Pages"):
                            extracted_files = []

                            if extract_all:
                                pages_to_extract = range(page_count)
                            else:
                                pages_to_extract = [page_to_extract - 1] if page_to_extract else [0]

                            for page_num in pages_to_extract:
                                image.seek(page_num)
                                page_image = image.copy()

                                # Convert if necessary
                                if output_format == 'JPG' and page_image.mode in ('RGBA', 'LA', 'P'):
                                    rgb_image = Image.new('RGB', page_image.size, (255, 255, 255))
                                    rgb_image.paste(page_image,
                                                    mask=page_image.split()[-1] if 'A' in page_image.mode else None)
                                    page_image = rgb_image

                                img_bytes = pil_to_bytes(page_image, output_format)
                                filename = f"page_{page_num + 1}.{output_format.lower()}"
                                extracted_files.append({'name': filename, 'data': img_bytes})

                            # Create ZIP if multiple pages
                            if len(extracted_files) > 1:
                                zip_buffer = io.BytesIO()
                                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                                    for file_info in extracted_files:
                                        zip_file.writestr(file_info['name'], file_info['data'])

                                st.download_button(
                                    label="Download Extracted Pages (ZIP)",
                                    data=zip_buffer.getvalue(),
                                    file_name="extracted_pages.zip",
                                    mime="application/zip"
                                )
                            else:
                                # Single page download
                                file_info = extracted_files[0]
                                st.download_button(
                                    label=f"Download {file_info['name']}",
                                    data=file_info['data'],
                                    file_name=file_info['name'],
                                    mime=f"image/{output_format.lower()}"
                                )
                    else:
                        st.info("This TIFF file contains only one page.")

                except AttributeError:
                    st.info("This TIFF file contains only one page.")

            except Exception as e:
                st.error(f"Error processing TIFF: {str(e)}")

    else:  # Create Multi-page TIFF
        uploaded_files = st.file_uploader(
            "Choose image files to combine",
            type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
            accept_multiple_files=True
        )

        if uploaded_files:
            st.write(f"Selected {len(uploaded_files)} files")

            if st.button("Create Multi-page TIFF"):
                try:
                    images = []
                    for uploaded_file in uploaded_files:
                        image = load_image_from_upload(uploaded_file)
                        if image:
                            # Convert to RGB if necessary
                            if image.mode not in ['RGB', 'L']:
                                image = image.convert('RGB')
                            images.append(image)

                    if images:
                        # Save as multi-page TIFF
                        tiff_buffer = io.BytesIO()
                        images[0].save(
                            tiff_buffer,
                            format='TIFF',
                            save_all=True,
                            append_images=images[1:] if len(images) > 1 else []
                        )

                        st.success(f"Created multi-page TIFF with {len(images)} pages!")
                        st.download_button(
                            label="Download Multi-page TIFF",
                            data=tiff_buffer.getvalue(),
                            file_name="multipage.tiff",
                            mime="image/tiff"
                        )

                except Exception as e:
                    st.error(f"Error creating multi-page TIFF: {str(e)}")


def animated_gif_creator():
    st.subheader("Animated GIF Creator")
    st.write("Create animated GIFs from multiple images")

    uploaded_files = st.file_uploader(
        "Choose image files for animation",
        type=['jpg', 'jpeg', 'png', 'bmp'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} frames")

        # Animation settings
        col1, col2 = st.columns(2)
        with col1:
            duration = st.number_input("Frame duration (ms):", min_value=50, value=500)
            loop = st.number_input("Loop count (0 = infinite):", min_value=0, value=0)

        with col2:
            resize_frames = st.checkbox("Resize frames to uniform size")
            uniform_width = 400
            uniform_height = 300
            if resize_frames:
                uniform_width = st.number_input("Width:", min_value=1, value=400)
                uniform_height = st.number_input("Height:", min_value=1, value=300)

        if st.button("Create Animated GIF"):
            try:
                images = []
                for uploaded_file in uploaded_files:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        # Convert to RGB if necessary
                        if image.mode != 'RGB':
                            image = image.convert('RGB')

                        # Resize if requested
                        if resize_frames:
                            image = image.resize((uniform_width, uniform_height), Image.Resampling.LANCZOS)

                        images.append(image)

                if images:
                    # Create animated GIF
                    gif_buffer = io.BytesIO()
                    images[0].save(
                        gif_buffer,
                        format='GIF',
                        save_all=True,
                        append_images=images[1:] if len(images) > 1 else [],
                        duration=duration,
                        loop=loop,
                        optimize=True
                    )

                    st.success(f"Created animated GIF with {len(images)} frames!")

                    # Show preview
                    st.image(gif_buffer.getvalue(), caption="Animated GIF Preview")

                    st.download_button(
                        label="Download Animated GIF",
                        data=gif_buffer.getvalue(),
                        file_name="animated.gif",
                        mime="image/gif"
                    )

            except Exception as e:
                st.error(f"Error creating animated GIF: {str(e)}")


def heic_converter():
    st.subheader("HEIC/HEIF Converter")
    st.write("Convert HEIC/HEIF images to standard formats")

    st.info("Note: HEIC/HEIF conversion requires additional libraries that may not be available in all environments.")

    uploaded_file = st.file_uploader("Choose a HEIC/HEIF file", type=['heic', 'heif'])

    if uploaded_file is not None:
        try:
            from pillow_heif import register_heif_opener
            register_heif_opener()

            image = Image.open(uploaded_file)

            st.image(image, caption="HEIC/HEIF Image", use_column_width=True)

            target_format = st.selectbox("Target Format:", ['JPG', 'PNG', 'TIFF'])

            if target_format == 'JPG':
                quality = st.slider("Quality (1-100):", 1, 100, 95)

            if st.button("Convert HEIC/HEIF"):
                try:
                    converted_image = image.copy()

                    if target_format == 'JPG' and converted_image.mode in ('RGBA', 'LA'):
                        rgb_image = Image.new('RGB', converted_image.size, (255, 255, 255))
                        rgb_image.paste(converted_image,
                                        mask=converted_image.split()[-1] if 'A' in converted_image.mode else None)
                        converted_image = rgb_image

                    filename = os.path.splitext(uploaded_file.name)[0]
                    create_download_button(converted_image, f"{filename}_converted", target_format)

                    st.success(f"HEIC/HEIF converted to {target_format} successfully!")

                except Exception as e:
                    st.error(f"Conversion failed: {str(e)}")

        except ImportError:
            st.error("pillow-heif is required for HEIC/HEIF conversion. This feature is not available.")


def raw_converter():
    st.subheader("RAW Image Converter")
    st.write("Convert RAW camera files to standard formats")

    st.info("Note: RAW conversion requires additional libraries that may not be available in all environments.")

    uploaded_file = st.file_uploader("Choose a RAW file", type=['cr2', 'nef', 'arw', 'dng', 'raf'])

    if uploaded_file is not None:
        st.warning(
            "RAW conversion is a complex process that typically requires specialized libraries like rawpy/LibRaw. Basic conversion functionality would go here.")

        # Placeholder for RAW conversion logic
        st.info("In a production environment, this would use libraries like:")
        st.code("""
        import rawpy
        import imageio

        with rawpy.imread(raw_file) as raw:
            rgb = raw.postprocess()
            imageio.imsave('converted.tiff', rgb)
        """)


def ico_generator():
    st.subheader("ICO Generator")
    st.write("Generate ICO files for favicons and application icons")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Source Image", use_column_width=True)

            # ICO size options
            ico_sizes = st.multiselect(
                "Select ICO sizes to include:",
                [16, 24, 32, 48, 64, 128, 256],
                default=[16, 32, 48]
            )

            if st.button("Generate ICO"):
                try:
                    # Create ICO with multiple sizes
                    ico_images = []

                    for size in sorted(ico_sizes):
                        # Resize image
                        resized = image.copy()
                        resized = resized.resize((size, size), Image.Resampling.LANCZOS)

                        # Convert to RGBA if not already
                        if resized.mode != 'RGBA':
                            resized = resized.convert('RGBA')

                        ico_images.append(resized)

                    # Save as ICO
                    ico_buffer = io.BytesIO()
                    ico_images[0].save(
                        ico_buffer,
                        format='ICO',
                        sizes=[(img.width, img.height) for img in ico_images]
                    )

                    st.success(f"Generated ICO with {len(ico_sizes)} sizes!")

                    filename = os.path.splitext(uploaded_file.name)[0]
                    st.download_button(
                        label="Download ICO",
                        data=ico_buffer.getvalue(),
                        file_name=f"{filename}.ico",
                        mime="image/x-icon"
                    )

                except Exception as e:
                    st.error(f"ICO generation failed: {str(e)}")

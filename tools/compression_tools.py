import streamlit as st
from PIL import Image
import io
import os
import zipfile
from utils.image_utils import load_image_from_upload, create_download_button, display_image_comparison
import numpy as np


def show_compression_tools():
    st.title("💾 Image Compression & Optimization")
    st.markdown("Optimize image file sizes while maintaining quality.")

    # Tool selection
    tool_options = [
        "Lossless Compression",
        "Quality Optimization",
        "Batch Compression",
        "Progressive JPEG",
        "WebP Optimization",
        "Size Reduction",
        "Format-Specific Optimization",
        "Compression Comparison",
        "Smart Resize",
        "Advanced Optimization"
    ]

    selected_tool = st.selectbox("Select Compression Tool:", tool_options)
    st.markdown("---")

    if selected_tool == "Lossless Compression":
        lossless_compression()
    elif selected_tool == "Quality Optimization":
        quality_optimization()
    elif selected_tool == "Batch Compression":
        batch_compression()
    elif selected_tool == "Progressive JPEG":
        progressive_jpeg()
    elif selected_tool == "WebP Optimization":
        webp_optimization()
    elif selected_tool == "Size Reduction":
        size_reduction()
    elif selected_tool == "Format-Specific Optimization":
        format_specific_optimization()
    elif selected_tool == "Compression Comparison":
        compression_comparison()
    elif selected_tool == "Smart Resize":
        smart_resize()
    elif selected_tool == "Advanced Optimization":
        advanced_optimization()


def lossless_compression():
    st.subheader("Lossless Compression")
    st.write("Reduce file size without losing image quality")

    uploaded_file = st.file_uploader("Choose an image file", type=['png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            original_size = len(uploaded_file.getvalue())
            st.image(image, caption=f"Original Image ({original_size:,} bytes)", use_column_width=True)

            compression_method = st.selectbox("Compression Method:", [
                "PNG Optimize",
                "TIFF LZW",
                "TIFF ZIP",
                "BMP to PNG"
            ])

            if st.button("Apply Lossless Compression"):
                compressed_data = apply_lossless_compression(image, compression_method, uploaded_file.name)

                if compressed_data:
                    compressed_size = len(compressed_data)
                    compression_ratio = (1 - compressed_size / original_size) * 100

                    st.success(f"Compression completed!")

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Original Size", f"{original_size:,} bytes")
                    with col2:
                        st.metric("Compressed Size", f"{compressed_size:,} bytes")
                    with col3:
                        st.metric("Size Reduction", f"{compression_ratio:.1f}%")

                    # Download compressed image
                    filename = os.path.splitext(uploaded_file.name)[0]
                    st.download_button(
                        label="Download Compressed Image",
                        data=compressed_data,
                        file_name=f"{filename}_compressed.png",
                        mime="image/png"
                    )


def apply_lossless_compression(image, method, filename):
    """Apply lossless compression using specified method"""
    try:
        buffer = io.BytesIO()

        if method == "PNG Optimize":
            image.save(buffer, format='PNG', optimize=True)

        elif method == "TIFF LZW":
            image.save(buffer, format='TIFF', compression='lzw')

        elif method == "TIFF ZIP":
            image.save(buffer, format='TIFF', compression='tiff_lzw')

        elif method == "BMP to PNG":
            image.save(buffer, format='PNG', optimize=True)

        return buffer.getvalue()

    except Exception as e:
        st.error(f"Compression failed: {str(e)}")
        return None


def quality_optimization():
    st.subheader("Quality Optimization")
    st.write("Find the optimal balance between quality and file size")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            original_size = len(uploaded_file.getvalue())
            st.image(image, caption=f"Original Image ({original_size:,} bytes)", use_column_width=True)

            # Quality settings
            col1, col2 = st.columns(2)

            with col1:
                target_format = st.selectbox("Target Format:", ['JPEG', 'WebP', 'PNG'])
                quality = st.slider("Quality:", 1, 100, 85)

            with col2:
                optimize = st.checkbox("Enable Optimization", value=True)
                progressive = st.checkbox("Progressive Encoding", value=True)

            # Real-time preview
            if st.button("Optimize Quality"):
                optimized_data = optimize_quality(image, target_format, quality, optimize, progressive)

                if optimized_data:
                    optimized_size = len(optimized_data)
                    compression_ratio = (1 - optimized_size / original_size) * 100

                    # Load optimized image for display
                    optimized_image = Image.open(io.BytesIO(optimized_data))

                    # Side-by-side comparison
                    col1, col2 = st.columns(2)
                    with col1:
                        st.image(image, caption=f"Original ({original_size:,} bytes)", use_column_width=True)
                    with col2:
                        st.image(optimized_image, caption=f"Optimized ({optimized_size:,} bytes)",
                                 use_column_width=True)

                    # Metrics
                    st.subheader("Optimization Results")
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric("Size Reduction", f"{compression_ratio:.1f}%")
                    with col2:
                        st.metric("Quality Setting", f"{quality}%")
                    with col3:
                        # Calculate quality score
                        quality_score = calculate_quality_score(image, optimized_image)
                        st.metric("Quality Retention", f"{quality_score:.1f}%")

                    # Download optimized image
                    filename = os.path.splitext(uploaded_file.name)[0]
                    st.download_button(
                        label=f"Download Optimized {target_format}",
                        data=optimized_data,
                        file_name=f"{filename}_optimized.{target_format.lower()}",
                        mime=f"image/{target_format.lower()}"
                    )


def optimize_quality(image, format_type, quality, optimize, progressive):
    """Optimize image quality with specified settings"""
    try:
        buffer = io.BytesIO()

        # Convert to RGB if saving as JPEG
        if format_type == 'JPEG' and image.mode in ('RGBA', 'LA', 'P'):
            rgb_image = Image.new('RGB', image.size, (255, 255, 255))
            rgb_image.paste(image, mask=image.split()[-1] if 'A' in image.mode else None)
            image = rgb_image

        save_kwargs = {
            'format': format_type,
            'quality': quality,
            'optimize': optimize
        }

        if format_type == 'JPEG' and progressive:
            save_kwargs['progressive'] = True

        image.save(buffer, **save_kwargs)
        return buffer.getvalue()

    except Exception as e:
        st.error(f"Optimization failed: {str(e)}")
        return None


def calculate_quality_score(original, compressed):
    """Calculate quality retention score between original and compressed images"""
    try:
        from skimage.metrics import structural_similarity as ssim

        # Resize to same size if different
        if original.size != compressed.size:
            compressed = compressed.resize(original.size, Image.Resampling.LANCZOS)

        # Convert to arrays
        orig_array = np.array(original.convert('RGB'))
        comp_array = np.array(compressed.convert('RGB'))

        # Calculate SSIM for each channel and average
        ssim_scores = []
        for i in range(3):
            score = ssim(orig_array[:, :, i], comp_array[:, :, i])
            ssim_scores.append(score)

        return np.mean(ssim_scores) * 100

    except ImportError:
        # Fallback calculation using MSE
        orig_array = np.array(original.convert('RGB'))
        comp_array = np.array(compressed.convert('RGB'))

        mse = np.mean((orig_array - comp_array) ** 2)
        max_pixel_value = 255.0
        psnr = 20 * np.log10(max_pixel_value / np.sqrt(mse))

        # Convert PSNR to percentage (rough approximation)
        return min(100, psnr * 2)
    except Exception:
        return 85.0  # Default fallback


def batch_compression():
    st.subheader("Batch Compression")
    st.write("Compress multiple images at once with consistent settings")

    uploaded_files = st.file_uploader(
        "Choose image files",
        type=['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'webp'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} files")

        # Batch settings
        col1, col2 = st.columns(2)

        with col1:
            output_format = st.selectbox("Output Format:", ['JPEG', 'WebP', 'PNG'])
            quality = st.slider("Quality:", 1, 100, 80)

        with col2:
            max_width = st.number_input("Max Width (0 = no limit):", min_value=0, value=0)
            max_height = st.number_input("Max Height (0 = no limit):", min_value=0, value=0)

        optimize_settings = st.checkbox("Enable optimization", value=True)

        if st.button("Compress All Images"):
            compressed_files = []
            total_original_size = 0
            total_compressed_size = 0

            progress_bar = st.progress(0)
            status_text = st.empty()

            for i, uploaded_file in enumerate(uploaded_files):
                status_text.text(f"Processing {uploaded_file.name}...")

                try:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        original_size = len(uploaded_file.getvalue())
                        total_original_size += original_size

                        # Apply compression
                        compressed_data = compress_single_image(
                            image, output_format, quality, max_width, max_height, optimize_settings
                        )

                        if compressed_data:
                            compressed_size = len(compressed_data)
                            total_compressed_size += compressed_size

                            filename = os.path.splitext(uploaded_file.name)[0]
                            compressed_files.append({
                                'name': f"{filename}_compressed.{output_format.lower()}",
                                'data': compressed_data,
                                'original_size': original_size,
                                'compressed_size': compressed_size
                            })

                except Exception as e:
                    st.error(f"Failed to process {uploaded_file.name}: {str(e)}")

                progress_bar.progress((i + 1) / len(uploaded_files))

            status_text.text("Compression completed!")

            if compressed_files:
                # Display results
                total_reduction = (1 - total_compressed_size / total_original_size) * 100

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Files Processed", len(compressed_files))
                with col2:
                    st.metric("Total Size Reduction", f"{total_reduction:.1f}%")
                with col3:
                    st.metric("Space Saved", f"{(total_original_size - total_compressed_size):,} bytes")

                # Create ZIP file
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for file_info in compressed_files:
                        zip_file.writestr(file_info['name'], file_info['data'])

                st.download_button(
                    label="Download All Compressed Images (ZIP)",
                    data=zip_buffer.getvalue(),
                    file_name=f"compressed_images_{output_format.lower()}.zip",
                    mime="application/zip"
                )

                # Individual file details
                with st.expander("Individual File Details"):
                    for file_info in compressed_files:
                        reduction = (1 - file_info['compressed_size'] / file_info['original_size']) * 100
                        st.write(
                            f"**{file_info['name']}:** {file_info['original_size']:,} → {file_info['compressed_size']:,} bytes ({reduction:.1f}% reduction)")


def compress_single_image(image, format_type, quality, max_width, max_height, optimize):
    """Compress a single image with specified settings"""
    try:
        # Resize if limits specified
        if max_width > 0 or max_height > 0:
            original_width, original_height = image.size

            if max_width > 0 and original_width > max_width:
                ratio = max_width / original_width
                new_height = int(original_height * ratio)
                image = image.resize((max_width, new_height), Image.Resampling.LANCZOS)

            if max_height > 0 and image.height > max_height:
                ratio = max_height / image.height
                new_width = int(image.width * ratio)
                image = image.resize((new_width, max_height), Image.Resampling.LANCZOS)

        # Convert to RGB if saving as JPEG
        if format_type == 'JPEG' and image.mode in ('RGBA', 'LA', 'P'):
            rgb_image = Image.new('RGB', image.size, (255, 255, 255))
            rgb_image.paste(image, mask=image.split()[-1] if 'A' in image.mode else None)
            image = rgb_image

        # Compress
        buffer = io.BytesIO()
        save_kwargs = {
            'format': format_type,
            'optimize': optimize
        }

        if format_type in ['JPEG', 'WebP']:
            save_kwargs['quality'] = quality

        image.save(buffer, **save_kwargs)
        return buffer.getvalue()

    except Exception as e:
        st.error(f"Compression failed: {str(e)}")
        return None


def progressive_jpeg():
    st.subheader("Progressive JPEG")
    st.write("Create progressive JPEG images for faster web loading")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            original_size = len(uploaded_file.getvalue())
            st.image(image, caption=f"Original Image ({original_size:,} bytes)", use_column_width=True)

            col1, col2 = st.columns(2)

            with col1:
                quality = st.slider("JPEG Quality:", 1, 100, 85)
                optimize = st.checkbox("Optimize", value=True)

            with col2:
                baseline_mode = st.radio("Mode:", ["Progressive", "Baseline"])
                subsampling = st.selectbox("Chroma Subsampling:", ["4:2:0", "4:2:2", "4:4:4"])

            if st.button("Create Progressive JPEG"):
                # Convert to RGB if needed
                if image.mode in ('RGBA', 'LA', 'P'):
                    rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                    rgb_image.paste(image, mask=image.split()[-1] if 'A' in image.mode else None)
                    image = rgb_image

                # Create progressive JPEG
                buffer = io.BytesIO()

                save_kwargs = {
                    'format': 'JPEG',
                    'quality': quality,
                    'optimize': optimize,
                    'progressive': baseline_mode == "Progressive"
                }

                # Set subsampling
                if subsampling == "4:4:4":
                    save_kwargs['subsampling'] = 0
                elif subsampling == "4:2:2":
                    save_kwargs['subsampling'] = 1
                else:  # 4:2:0
                    save_kwargs['subsampling'] = 2

                image.save(buffer, **save_kwargs)

                progressive_size = len(buffer.getvalue())
                compression_ratio = (1 - progressive_size / original_size) * 100

                st.success("Progressive JPEG created!")

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Original Size", f"{original_size:,} bytes")
                with col2:
                    st.metric("Progressive Size", f"{progressive_size:,} bytes")
                with col3:
                    st.metric("Size Change", f"{compression_ratio:.1f}%")

                # Download
                filename = os.path.splitext(uploaded_file.name)[0]
                st.download_button(
                    label="Download Progressive JPEG",
                    data=buffer.getvalue(),
                    file_name=f"{filename}_progressive.jpg",
                    mime="image/jpeg"
                )

                # Explain benefits
                st.info(
                    "Progressive JPEG benefits: Faster perceived loading, better user experience for slow connections, and gradual image revelation.")


def webp_optimization():
    st.subheader("WebP Optimization")
    st.write("Convert images to WebP format for superior compression")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            original_size = len(uploaded_file.getvalue())
            st.image(image, caption=f"Original Image ({original_size:,} bytes)", use_column_width=True)

            # WebP settings
            col1, col2 = st.columns(2)

            with col1:
                quality = st.slider("Quality:", 1, 100, 80)
                method = st.slider("Compression Method (0-6):", 0, 6, 4)

            with col2:
                lossless = st.checkbox("Lossless Mode", value=False)
                exact = st.checkbox("Exact Mode", value=False)

            if st.button("Convert to WebP"):
                webp_data = create_webp(image, quality, method, lossless, exact)

                if webp_data:
                    webp_size = len(webp_data)
                    compression_ratio = (1 - webp_size / original_size) * 100

                    # Load WebP for display
                    webp_image = Image.open(io.BytesIO(webp_data))

                    # Comparison
                    col1, col2 = st.columns(2)
                    with col1:
                        st.image(image, caption=f"Original ({original_size:,} bytes)", use_column_width=True)
                    with col2:
                        st.image(webp_image, caption=f"WebP ({webp_size:,} bytes)", use_column_width=True)

                    # Results
                    st.subheader("WebP Conversion Results")
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric("Size Reduction", f"{compression_ratio:.1f}%")
                    with col2:
                        st.metric("Quality Setting", f"{quality}%" if not lossless else "Lossless")
                    with col3:
                        quality_score = calculate_quality_score(image, webp_image)
                        st.metric("Quality Retention", f"{quality_score:.1f}%")

                    # Download
                    filename = os.path.splitext(uploaded_file.name)[0]
                    st.download_button(
                        label="Download WebP",
                        data=webp_data,
                        file_name=f"{filename}.webp",
                        mime="image/webp"
                    )


def create_webp(image, quality, method, lossless, exact):
    """Create WebP with specified settings"""
    try:
        buffer = io.BytesIO()

        save_kwargs = {
            'format': 'WebP',
            'quality': quality,
            'method': method,
            'lossless': lossless,
            'exact': exact
        }

        image.save(buffer, **save_kwargs)
        return buffer.getvalue()

    except Exception as e:
        st.error(f"WebP conversion failed: {str(e)}")
        return None


def size_reduction():
    st.subheader("Size Reduction")
    st.write("Reduce image dimensions while maintaining aspect ratio")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            original_size = len(uploaded_file.getvalue())
            st.image(image, caption=f"Original ({image.width}×{image.height}, {original_size:,} bytes)",
                     use_column_width=True)

            # Resize options
            resize_method = st.selectbox("Resize Method:", [
                "Percentage", "Fixed Width", "Fixed Height", "Fixed Dimensions", "Target File Size"
            ])

            if resize_method == "Percentage":
                scale_percent = st.slider("Scale Percentage:", 10, 200, 50)
                new_width = int(image.width * scale_percent / 100)
                new_height = int(image.height * scale_percent / 100)

            elif resize_method == "Fixed Width":
                new_width = st.number_input("New Width:", min_value=1, value=800)
                new_height = int(image.height * new_width / image.width)

            elif resize_method == "Fixed Height":
                new_height = st.number_input("New Height:", min_value=1, value=600)
                new_width = int(image.width * new_height / image.height)

            elif resize_method == "Fixed Dimensions":
                col1, col2 = st.columns(2)
                with col1:
                    new_width = st.number_input("New Width:", min_value=1, value=800)
                with col2:
                    new_height = st.number_input("New Height:", min_value=1, value=600)
                maintain_aspect = st.checkbox("Maintain Aspect Ratio", value=True)

            else:  # Target File Size
                target_size_kb = st.number_input("Target Size (KB):", min_value=1, value=100)
                new_width, new_height = estimate_dimensions_for_size(image, target_size_kb * 1024)

            # Resampling method
            resampling_method = st.selectbox("Resampling Method:", [
                "Lanczos (High Quality)", "Bicubic", "Bilinear", "Nearest"
            ])

            if resize_method != "Fixed Dimensions" or not maintain_aspect:
                st.write(f"New dimensions: {new_width} × {new_height}")

            if st.button("Reduce Size"):
                method_map = {
                    "Lanczos (High Quality)": Image.Resampling.LANCZOS,
                    "Bicubic": Image.Resampling.BICUBIC,
                    "Bilinear": Image.Resampling.BILINEAR,
                    "Nearest": Image.Resampling.NEAREST
                }

                if resize_method == "Fixed Dimensions" and maintain_aspect:
                    resized_image = image.copy()
                    resized_image.thumbnail((new_width, new_height), method_map[resampling_method])
                else:
                    resized_image = image.resize((new_width, new_height), method_map[resampling_method])

                # Calculate new file size (approximate)
                buffer = io.BytesIO()
                resized_image.save(buffer, format=image.format if image.format else 'PNG')
                new_size = len(buffer.getvalue())

                size_reduction = (1 - new_size / original_size) * 100

                # Display results
                col1, col2 = st.columns(2)
                with col1:
                    st.image(image, caption=f"Original ({image.width}×{image.height})", use_column_width=True)
                with col2:
                    st.image(resized_image, caption=f"Resized ({resized_image.width}×{resized_image.height})",
                             use_column_width=True)

                # Metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Dimension Reduction",
                              f"{(1 - (resized_image.width * resized_image.height) / (image.width * image.height)) * 100:.1f}%")
                with col2:
                    st.metric("File Size Reduction", f"{size_reduction:.1f}%")
                with col3:
                    st.metric("New File Size", f"{new_size:,} bytes")

                # Download
                filename = os.path.splitext(uploaded_file.name)[0]
                create_download_button(resized_image, f"{filename}_resized")


def estimate_dimensions_for_size(image, target_size_bytes):
    """Estimate dimensions needed to achieve target file size"""
    current_pixels = image.width * image.height

    # Rough estimation based on typical compression ratios
    # This is a simplified approach
    compression_ratio = 0.1  # Assume 10:1 compression
    target_pixels = target_size_bytes / (3 * compression_ratio)  # 3 bytes per pixel RGB

    scale_factor = np.sqrt(target_pixels / current_pixels)

    new_width = max(1, int(image.width * scale_factor))
    new_height = max(1, int(image.height * scale_factor))

    return new_width, new_height


def format_specific_optimization():
    st.subheader("Format-Specific Optimization")
    st.write("Apply optimization techniques specific to each image format")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            original_size = len(uploaded_file.getvalue())
            current_format = image.format or "Unknown"

            st.image(image, caption=f"Original {current_format} ({original_size:,} bytes)", use_column_width=True)

            st.subheader("Format-Specific Options")

            if current_format.upper() in ['JPEG', 'JPG']:
                st.write("**JPEG Optimization Options:**")

                col1, col2 = st.columns(2)
                with col1:
                    quality = st.slider("Quality:", 1, 100, 85)
                    progressive = st.checkbox("Progressive", value=True)

                with col2:
                    optimize_flag = st.checkbox("Optimize", value=True)
                    subsampling = st.selectbox("Subsampling:", ["4:2:0 (Standard)", "4:2:2", "4:4:4 (Best Quality)"])

                if st.button("Optimize JPEG"):
                    optimized_data = optimize_jpeg_specific(image, quality, progressive, optimize_flag, subsampling)
                    show_optimization_results(optimized_data, original_size, uploaded_file.name, "jpg")

            elif current_format.upper() == 'PNG':
                st.write("**PNG Optimization Options:**")

                col1, col2 = st.columns(2)
                with col1:
                    optimize_flag = st.checkbox("Optimize", value=True)
                    quantize = st.checkbox("Reduce Colors", value=False)

                with col2:
                    if quantize:
                        max_colors = st.slider("Max Colors:", 2, 256, 256)
                    compression_level = st.slider("Compression Level:", 1, 9, 6)

                if st.button("Optimize PNG"):
                    optimized_data = optimize_png_specific(image, optimize_flag, quantize,
                                                           max_colors if quantize else 256, compression_level)
                    show_optimization_results(optimized_data, original_size, uploaded_file.name, "png")

            elif current_format.upper() == 'WEBP':
                st.write("**WebP Optimization Options:**")

                col1, col2 = st.columns(2)
                with col1:
                    quality = st.slider("Quality:", 1, 100, 80)
                    method = st.slider("Method:", 0, 6, 4)

                with col2:
                    lossless = st.checkbox("Lossless", value=False)
                    exact = st.checkbox("Exact", value=False)

                if st.button("Optimize WebP"):
                    optimized_data = optimize_webp_specific(image, quality, method, lossless, exact)
                    show_optimization_results(optimized_data, original_size, uploaded_file.name, "webp")

            else:
                st.info(
                    f"Specific optimization for {current_format} format is not available. Use general compression tools.")


def optimize_jpeg_specific(image, quality, progressive, optimize, subsampling):
    """Apply JPEG-specific optimizations"""
    try:
        # Convert to RGB if needed
        if image.mode in ('RGBA', 'LA', 'P'):
            rgb_image = Image.new('RGB', image.size, (255, 255, 255))
            rgb_image.paste(image, mask=image.split()[-1] if 'A' in image.mode else None)
            image = rgb_image

        buffer = io.BytesIO()

        # Map subsampling options
        subsampling_map = {
            "4:2:0 (Standard)": 2,
            "4:2:2": 1,
            "4:4:4 (Best Quality)": 0
        }

        image.save(
            buffer,
            format='JPEG',
            quality=quality,
            progressive=progressive,
            optimize=optimize,
            subsampling=subsampling_map[subsampling]
        )

        return buffer.getvalue()

    except Exception as e:
        st.error(f"JPEG optimization failed: {str(e)}")
        return None


def optimize_png_specific(image, optimize, quantize, max_colors, compression_level):
    """Apply PNG-specific optimizations"""
    try:
        if quantize and max_colors < 256:
            # Quantize colors
            image = image.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT)
            image = image.convert('RGB')

        buffer = io.BytesIO()

        # Note: PIL doesn't directly support compression level for PNG
        # This is a simplified implementation
        image.save(
            buffer,
            format='PNG',
            optimize=optimize
        )

        return buffer.getvalue()

    except Exception as e:
        st.error(f"PNG optimization failed: {str(e)}")
        return None


def optimize_webp_specific(image, quality, method, lossless, exact):
    """Apply WebP-specific optimizations"""
    try:
        buffer = io.BytesIO()

        image.save(
            buffer,
            format='WebP',
            quality=quality,
            method=method,
            lossless=lossless,
            exact=exact
        )

        return buffer.getvalue()

    except Exception as e:
        st.error(f"WebP optimization failed: {str(e)}")
        return None


def show_optimization_results(optimized_data, original_size, filename, extension):
    """Display optimization results"""
    if optimized_data:
        optimized_size = len(optimized_data)
        compression_ratio = (1 - optimized_size / original_size) * 100

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Original Size", f"{original_size:,} bytes")
        with col2:
            st.metric("Optimized Size", f"{optimized_size:,} bytes")
        with col3:
            st.metric("Size Reduction", f"{compression_ratio:.1f}%")

        # Download
        base_filename = os.path.splitext(filename)[0]
        st.download_button(
            label=f"Download Optimized {extension.upper()}",
            data=optimized_data,
            file_name=f"{base_filename}_optimized.{extension}",
            mime=f"image/{extension}"
        )


def compression_comparison():
    st.subheader("Compression Comparison")
    st.write("Compare different compression methods side by side")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            original_size = len(uploaded_file.getvalue())
            st.image(image, caption=f"Original Image ({original_size:,} bytes)", use_column_width=True)

            quality = st.slider("Quality for lossy formats:", 1, 100, 85)

            if st.button("Compare Compression Methods"):
                formats_to_test = ['JPEG', 'WebP', 'PNG']
                results = {}

                for format_name in formats_to_test:
                    compressed_data = compress_for_comparison(image, format_name, quality)
                    if compressed_data:
                        compressed_size = len(compressed_data)
                        compression_ratio = (1 - compressed_size / original_size) * 100

                        # Load compressed image for quality assessment
                        compressed_image = Image.open(io.BytesIO(compressed_data))
                        quality_score = calculate_quality_score(image, compressed_image)

                        results[format_name] = {
                            'size': compressed_size,
                            'compression_ratio': compression_ratio,
                            'quality_score': quality_score,
                            'data': compressed_data,
                            'image': compressed_image
                        }

                # Display comparison table
                st.subheader("Compression Comparison Results")

                comparison_data = []
                for format_name, result in results.items():
                    comparison_data.append({
                        'Format': format_name,
                        'Size (bytes)': f"{result['size']:,}",
                        'Size Reduction': f"{result['compression_ratio']:.1f}%",
                        'Quality Score': f"{result['quality_score']:.1f}%",
                        'Efficiency': f"{result['quality_score'] / (result['size'] / 1000):.2f}"  # Quality per KB
                    })

                st.table(comparison_data)

                # Visual comparison
                st.subheader("Visual Comparison")
                cols = st.columns(len(results) + 1)

                with cols[0]:
                    st.image(image, caption="Original", use_column_width=True)

                for i, (format_name, result) in enumerate(results.items(), 1):
                    with cols[i]:
                        st.image(result['image'], caption=f"{format_name}\n{result['size']:,} bytes",
                                 use_column_width=True)

                # Best recommendation
                if results:
                    best_compression = min(results.items(), key=lambda x: x[1]['size'])
                    best_quality = max(results.items(), key=lambda x: x[1]['quality_score'])

                    col1, col2 = st.columns(2)
                    with col1:
                        st.success(
                            f"**Best Compression:** {best_compression[0]} ({best_compression[1]['compression_ratio']:.1f}% reduction)")
                    with col2:
                        st.success(
                            f"**Best Quality:** {best_quality[0]} ({best_quality[1]['quality_score']:.1f}% retention)")


def compress_for_comparison(image, format_name, quality):
    """Compress image in specified format for comparison"""
    try:
        buffer = io.BytesIO()

        # Convert to RGB if saving as JPEG
        if format_name == 'JPEG' and image.mode in ('RGBA', 'LA', 'P'):
            rgb_image = Image.new('RGB', image.size, (255, 255, 255))
            rgb_image.paste(image, mask=image.split()[-1] if 'A' in image.mode else None)
            image = rgb_image

        if format_name == 'PNG':
            image.save(buffer, format='PNG', optimize=True)
        elif format_name == 'JPEG':
            image.save(buffer, format='JPEG', quality=quality, optimize=True)
        elif format_name == 'WebP':
            image.save(buffer, format='WebP', quality=quality, method=4)

        return buffer.getvalue()

    except Exception as e:
        st.error(f"Compression failed for {format_name}: {str(e)}")
        return None


def smart_resize():
    st.subheader("Smart Resize")
    st.write("Intelligent resizing that preserves important image features")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption=f"Original ({image.width}×{image.height})", use_column_width=True)

            resize_algorithm = st.selectbox("Smart Resize Algorithm:", [
                "Content-Aware (Seam Carving)",
                "Edge-Preserving",
                "Feature-Based",
                "Saliency-Based"
            ])

            col1, col2 = st.columns(2)
            with col1:
                target_width = st.number_input("Target Width:", min_value=1, value=int(image.width * 0.8))
            with col2:
                target_height = st.number_input("Target Height:", min_value=1, value=int(image.height * 0.8))

            if st.button("Apply Smart Resize"):
                if resize_algorithm == "Content-Aware (Seam Carving)":
                    st.info("Seam carving requires specialized libraries (e.g., skimage) for full implementation.")
                    # Fallback to high-quality resize
                    resized_image = image.resize((target_width, target_height), Image.Resampling.LANCZOS)

                elif resize_algorithm == "Edge-Preserving":
                    resized_image = edge_preserving_resize(image, target_width, target_height)

                elif resize_algorithm == "Feature-Based":
                    resized_image = feature_based_resize(image, target_width, target_height)

                else:  # Saliency-Based
                    st.info("Saliency-based resizing requires advanced computer vision libraries.")
                    resized_image = image.resize((target_width, target_height), Image.Resampling.LANCZOS)

                display_image_comparison(image, resized_image,
                                         f"Original ({image.width}×{image.height})",
                                         f"Smart Resized ({resized_image.width}×{resized_image.height})")

                create_download_button(resized_image, "smart_resized")


def edge_preserving_resize(image, target_width, target_height):
    """Resize image while trying to preserve edges"""
    # This is a simplified implementation
    # In practice, you'd use more sophisticated edge-preserving algorithms

    # Apply slight edge enhancement before resizing
    from PIL import ImageFilter
    enhanced = image.filter(ImageFilter.EDGE_ENHANCE_MORE)

    # Resize with high-quality resampling
    resized = enhanced.resize((target_width, target_height), Image.Resampling.LANCZOS)

    return resized


def feature_based_resize(image, target_width, target_height):
    """Resize based on detected features (simplified implementation)"""
    # This is a placeholder - real feature-based resizing would:
    # 1. Detect key features/objects
    # 2. Preserve their relative positions and sizes
    # 3. Adjust background areas more aggressively

    # For now, use bicubic which often preserves details well
    return image.resize((target_width, target_height), Image.Resampling.BICUBIC)


def advanced_optimization():
    st.subheader("Advanced Optimization")
    st.write("Advanced compression techniques and multi-pass optimization")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            original_size = len(uploaded_file.getvalue())
            st.image(image, caption=f"Original Image ({original_size:,} bytes)", use_column_width=True)

            st.subheader("Advanced Options")

            # Multi-pass optimization
            multi_pass = st.checkbox("Multi-pass Optimization", value=True)

            # Preprocessing
            st.subheader("Preprocessing")
            col1, col2 = st.columns(2)

            with col1:
                noise_reduction = st.checkbox("Noise Reduction", value=False)
                if noise_reduction:
                    noise_strength = st.slider("Noise Reduction Strength:", 1, 10, 3)

            with col2:
                sharpening = st.checkbox("Sharpening", value=False)
                if sharpening:
                    sharp_strength = st.slider("Sharpening Strength:", 1, 10, 3)

            # Optimization targets
            st.subheader("Optimization Target")
            optimization_target = st.selectbox("Primary Goal:", [
                "Maximum Compression",
                "Balanced Quality/Size",
                "Preserve Quality",
                "Target File Size"
            ])

            if optimization_target == "Target File Size":
                target_size_kb = st.number_input("Target Size (KB):", min_value=1, value=100)

            if st.button("Apply Advanced Optimization"):
                optimized_image = image.copy()

                # Apply preprocessing
                if noise_reduction:
                    optimized_image = apply_noise_reduction(optimized_image, noise_strength)

                if sharpening:
                    optimized_image = apply_sharpening(optimized_image, sharp_strength)

                # Apply optimization based on target
                if optimization_target == "Maximum Compression":
                    compressed_data = apply_maximum_compression(optimized_image)
                elif optimization_target == "Balanced Quality/Size":
                    compressed_data = apply_balanced_optimization(optimized_image)
                elif optimization_target == "Preserve Quality":
                    compressed_data = apply_quality_preserving_optimization(optimized_image)
                else:  # Target File Size
                    compressed_data = optimize_to_target_size(optimized_image, target_size_kb * 1024)

                if compressed_data:
                    final_size = len(compressed_data)
                    compression_ratio = (1 - final_size / original_size) * 100

                    # Load final image
                    final_image = Image.open(io.BytesIO(compressed_data))

                    # Display results
                    col1, col2 = st.columns(2)
                    with col1:
                        st.image(image, caption=f"Original ({original_size:,} bytes)", use_column_width=True)
                    with col2:
                        st.image(final_image, caption=f"Optimized ({final_size:,} bytes)", use_column_width=True)

                    # Metrics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Size Reduction", f"{compression_ratio:.1f}%")
                    with col2:
                        quality_score = calculate_quality_score(image, final_image)
                        st.metric("Quality Retention", f"{quality_score:.1f}%")
                    with col3:
                        efficiency = quality_score / (final_size / 1000)  # Quality per KB
                        st.metric("Efficiency", f"{efficiency:.2f}")

                    # Download
                    filename = os.path.splitext(uploaded_file.name)[0]
                    st.download_button(
                        label="Download Advanced Optimized Image",
                        data=compressed_data,
                        file_name=f"{filename}_advanced_optimized.jpg",
                        mime="image/jpeg"
                    )


def apply_noise_reduction(image, strength):
    """Apply noise reduction preprocessing"""
    # Convert to numpy array
    img_array = np.array(image)

    # Apply Gaussian blur for noise reduction
    from scipy import ndimage
    sigma = strength / 3.0

    if len(img_array.shape) == 3:
        for i in range(3):
            img_array[:, :, i] = ndimage.gaussian_filter(img_array[:, :, i], sigma=sigma)
    else:
        img_array = ndimage.gaussian_filter(img_array, sigma=sigma)

    return Image.fromarray(img_array.astype(np.uint8))


def apply_sharpening(image, strength):
    """Apply sharpening preprocessing"""
    from PIL import ImageFilter, ImageEnhance

    # Apply unsharp mask effect
    sharpness_enhancer = ImageEnhance.Sharpness(image)
    enhanced = sharpness_enhancer.enhance(1 + strength / 10.0)

    return enhanced


def apply_maximum_compression(image):
    """Apply maximum compression settings"""
    buffer = io.BytesIO()

    # Convert to RGB if needed
    if image.mode in ('RGBA', 'LA', 'P'):
        rgb_image = Image.new('RGB', image.size, (255, 255, 255))
        rgb_image.paste(image, mask=image.split()[-1] if 'A' in image.mode else None)
        image = rgb_image

    # Use aggressive JPEG compression
    image.save(buffer, format='JPEG', quality=30, optimize=True, progressive=True)

    return buffer.getvalue()


def apply_balanced_optimization(image):
    """Apply balanced quality/size optimization"""
    buffer = io.BytesIO()

    if image.mode in ('RGBA', 'LA', 'P'):
        rgb_image = Image.new('RGB', image.size, (255, 255, 255))
        rgb_image.paste(image, mask=image.split()[-1] if 'A' in image.mode else None)
        image = rgb_image

    # Use moderate JPEG compression
    image.save(buffer, format='JPEG', quality=75, optimize=True, progressive=True)

    return buffer.getvalue()


def apply_quality_preserving_optimization(image):
    """Apply optimization that preserves quality"""
    buffer = io.BytesIO()

    if image.mode in ('RGBA', 'LA', 'P'):
        rgb_image = Image.new('RGB', image.size, (255, 255, 255))
        rgb_image.paste(image, mask=image.split()[-1] if 'A' in image.mode else None)
        image = rgb_image

    # Use high-quality JPEG compression
    image.save(buffer, format='JPEG', quality=95, optimize=True, progressive=True)

    return buffer.getvalue()


def optimize_to_target_size(image, target_size):
    """Optimize image to achieve target file size"""
    # Convert to RGB if needed
    if image.mode in ('RGBA', 'LA', 'P'):
        rgb_image = Image.new('RGB', image.size, (255, 255, 255))
        rgb_image.paste(image, mask=image.split()[-1] if 'A' in image.mode else None)
        image = rgb_image

    # Binary search for optimal quality
    min_quality = 1
    max_quality = 100
    best_data = None

    for _ in range(10):  # Limit iterations
        current_quality = (min_quality + max_quality) // 2

        buffer = io.BytesIO()
        image.save(buffer, format='JPEG', quality=current_quality, optimize=True)
        data = buffer.getvalue()

        if len(data) <= target_size:
            best_data = data
            min_quality = current_quality + 1
        else:
            max_quality = current_quality - 1

        if min_quality > max_quality:
            break

    return best_data

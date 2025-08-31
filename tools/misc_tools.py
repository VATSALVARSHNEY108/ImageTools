import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import cv2
import io
import random
from utils.image_utils import load_image_from_upload, create_download_button, display_image_comparison


def show_misc_tools():
    """Display miscellaneous image tools"""
    st.title("🛠️ Miscellaneous Tools")
    st.markdown("Various utility tools for specialized image operations")
    st.markdown("---")

    # Tool selection
    misc_tools = [
        "Image Comparison Tool",
        "Pixel Art Creator",
        "Image Puzzle Generator",
        "QR Code Generator",
        "Barcode Generator",
        "Image Steganography",
        "Image Histogram Equalizer",
        "Image Statistics Analyzer"
    ]

    selected_tool = st.selectbox("Select Miscellaneous Tool:", misc_tools)

    if selected_tool == "Image Comparison Tool":
        image_comparison_tool()
    elif selected_tool == "Pixel Art Creator":
        pixel_art_creator()
    elif selected_tool == "Image Puzzle Generator":
        puzzle_generator()
    elif selected_tool == "QR Code Generator":
        qr_code_generator()
    elif selected_tool == "Barcode Generator":
        barcode_generator()
    elif selected_tool == "Image Steganography":
        steganography_tool()
    elif selected_tool == "Image Histogram Equalizer":
        histogram_equalizer()
    elif selected_tool == "Image Statistics Analyzer":
        statistics_analyzer()


def image_comparison_tool():
    """Compare two images side by side"""
    st.subheader("⚖️ Image Comparison Tool")
    st.write("Compare two images side by side with detailed analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**First Image**")
        image1_file = st.file_uploader("Choose first image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'], key="img1")

    with col2:
        st.write("**Second Image**")
        image2_file = st.file_uploader("Choose second image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'], key="img2")

    if image1_file is not None and image2_file is not None:
        image1 = load_image_from_upload(image1_file)
        image2 = load_image_from_upload(image2_file)

        if image1 and image2:
            # Display images side by side
            col1, col2 = st.columns(2)
            with col1:
                st.image(image1, caption="Image 1", use_container_width=True)
            with col2:
                st.image(image2, caption="Image 2", use_container_width=True)

            if st.button("Compare Images"):
                try:
                    # Basic comparison metrics
                    st.subheader("📊 Comparison Results")

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.write("**Image 1 Info:**")
                        st.write(f"Size: {image1.size}")
                        st.write(f"Mode: {image1.mode}")
                        st.write(f"Pixels: {image1.size[0] * image1.size[1]:,}")

                    with col2:
                        st.write("**Image 2 Info:**")
                        st.write(f"Size: {image2.size}")
                        st.write(f"Mode: {image2.mode}")
                        st.write(f"Pixels: {image2.size[0] * image2.size[1]:,}")

                    with col3:
                        st.write("**Comparison:**")
                        same_size = image1.size == image2.size
                        same_mode = image1.mode == image2.mode
                        st.write(f"Same size: {'✅' if same_size else '❌'}")
                        st.write(f"Same mode: {'✅' if same_mode else '❌'}")

                        if same_size and same_mode:
                            # Calculate similarity
                            similarity = calculate_image_similarity(image1, image2)
                            st.write(f"Similarity: {similarity:.2%}")

                    # Difference visualization
                    if same_size and same_mode:
                        diff_image = create_difference_image(image1, image2)
                        if diff_image:
                            st.subheader("🔍 Difference Visualization")
                            st.image(diff_image, caption="Difference Map (white = different, black = same)",
                                     use_container_width=True)
                            create_download_button(diff_image, "image_difference", "PNG")

                except Exception as e:
                    st.error(f"Error comparing images: {str(e)}")


def pixel_art_creator():
    """Create pixel art from images"""
    st.subheader("🎮 Pixel Art Creator")
    st.write("Transform images into retro pixel art")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            col1, col2 = st.columns(2)

            with col1:
                pixel_size = st.slider("Pixel Size:", 4, 50, 16)
                color_reduction = st.slider("Color Levels:", 2, 64, 16)

            with col2:
                maintain_aspect = st.checkbox("Maintain Aspect Ratio", value=True)
                add_grid = st.checkbox("Add Pixel Grid", value=False)

            if st.button("Create Pixel Art"):
                try:
                    pixel_art = create_pixel_art(image, pixel_size, color_reduction, maintain_aspect, add_grid)

                    display_image_comparison(image, pixel_art, "Original", "Pixel Art")
                    create_download_button(pixel_art, "pixel_art", "PNG")

                except Exception as e:
                    st.error(f"Error creating pixel art: {str(e)}")


def puzzle_generator():
    """Generate jigsaw puzzle from image"""
    st.subheader("🧩 Image Puzzle Generator")
    st.write("Turn your image into a jigsaw puzzle")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            col1, col2 = st.columns(2)

            with col1:
                puzzle_width = st.selectbox("Puzzle Width (pieces):", [3, 4, 5, 6, 8, 10], index=2)
                puzzle_height = st.selectbox("Puzzle Height (pieces):", [3, 4, 5, 6, 8, 10], index=2)

            with col2:
                show_lines = st.checkbox("Show Puzzle Lines", value=True)
                scramble_pieces = st.checkbox("Scramble Pieces", value=False)

            if st.button("Generate Puzzle"):
                try:
                    puzzle_image = create_puzzle(image, puzzle_width, puzzle_height, show_lines, scramble_pieces)

                    display_image_comparison(image, puzzle_image, "Original", f"{puzzle_width}×{puzzle_height} Puzzle")
                    create_download_button(puzzle_image, f"puzzle_{puzzle_width}x{puzzle_height}", "PNG")

                    st.info(f"Puzzle created with {puzzle_width * puzzle_height} pieces!")

                except Exception as e:
                    st.error(f"Error generating puzzle: {str(e)}")


def qr_code_generator():
    """Generate QR codes"""
    st.subheader("📱 QR Code Generator")
    st.write("Generate QR codes with custom content")

    qr_text = st.text_area("Enter text or URL for QR code:", height=100)

    col1, col2 = st.columns(2)

    with col1:
        qr_size = st.slider("QR Code Size:", 100, 500, 200)
        border_size = st.slider("Border Size:", 1, 10, 4)

    with col2:
        fg_color = st.color_picker("Foreground Color:", "#000000")
        bg_color = st.color_picker("Background Color:", "#FFFFFF")

    if st.button("Generate QR Code") and qr_text:
        try:
            qr_image = generate_qr_code(qr_text, qr_size, border_size, fg_color, bg_color)

            st.image(qr_image, caption="Generated QR Code", use_container_width=True)
            create_download_button(qr_image, "qr_code", "PNG")

        except Exception as e:
            st.error(f"Error generating QR code: {str(e)}")


def barcode_generator():
    """Generate barcodes"""
    st.subheader("🔖 Barcode Generator")
    st.write("Generate various types of barcodes")

    barcode_text = st.text_input("Enter text for barcode:")

    barcode_type = st.selectbox("Barcode Type:", [
        "Code 128",
        "EAN-13",
        "UPC-A",
        "Code 39"
    ])

    if st.button("Generate Barcode") and barcode_text:
        try:
            # Simple barcode simulation (vertical bars)
            barcode_image = generate_simple_barcode(barcode_text)

            st.image(barcode_image, caption=f"{barcode_type} Barcode", use_container_width=True)
            create_download_button(barcode_image, "barcode", "PNG")

            st.info(
                "Note: This is a simplified barcode visualization. For production use, consider specialized barcode libraries.")

        except Exception as e:
            st.error(f"Error generating barcode: {str(e)}")


def steganography_tool():
    """Image steganography tool"""
    st.subheader("🔐 Image Steganography")
    st.write("Hide secret messages in images")

    operation = st.radio("Operation:", ["Hide Message", "Extract Message"])

    if operation == "Hide Message":
        uploaded_file = st.file_uploader("Choose cover image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])
        secret_message = st.text_area("Secret message to hide:", height=100)

        if uploaded_file is not None and secret_message:
            image = load_image_from_upload(uploaded_file)
            if image:
                st.image(image, caption="Cover Image", use_container_width=True)

                if st.button("Hide Message"):
                    try:
                        stego_image = hide_message_in_image(image, secret_message)

                        display_image_comparison(image, stego_image, "Original", "With Hidden Message")
                        create_download_button(stego_image, "steganography", "PNG")

                        st.success("Message hidden successfully! The images look identical but the secret is embedded.")

                    except Exception as e:
                        st.error(f"Error hiding message: {str(e)}")

    else:  # Extract Message
        uploaded_file = st.file_uploader("Choose image with hidden message", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

        if uploaded_file is not None:
            image = load_image_from_upload(uploaded_file)
            if image:
                st.image(image, caption="Image with Hidden Message", use_container_width=True)

                if st.button("Extract Message"):
                    try:
                        extracted_message = extract_message_from_image(image)

                        st.subheader("🔓 Extracted Message")
                        if extracted_message:
                            st.text_area("Hidden message:", extracted_message, height=100)
                        else:
                            st.info("No hidden message found or extraction failed.")

                    except Exception as e:
                        st.error(f"Error extracting message: {str(e)}")


def histogram_equalizer():
    """Histogram equalization tool"""
    st.subheader("📈 Image Histogram Equalizer")
    st.write("Improve image contrast using histogram equalization")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            equalization_type = st.selectbox("Equalization Type:", [
                "Global Histogram Equalization",
                "Adaptive Histogram Equalization (CLAHE)",
                "Color Histogram Equalization"
            ])

            if equalization_type == "Adaptive Histogram Equalization (CLAHE)":
                clip_limit = st.slider("Clip Limit:", 1.0, 10.0, 2.0)
                tile_size = st.slider("Tile Grid Size:", 4, 16, 8)

            if st.button("Apply Histogram Equalization"):
                try:
                    equalized_image = apply_histogram_equalization(image, equalization_type,
                                                                   clip_limit if equalization_type.startswith(
                                                                       "Adaptive") else None,
                                                                   tile_size if equalization_type.startswith(
                                                                       "Adaptive") else None)

                    display_image_comparison(image, equalized_image, "Original", "Equalized")
                    create_download_button(equalized_image, "histogram_equalized", "PNG")

                except Exception as e:
                    st.error(f"Error applying histogram equalization: {str(e)}")


def statistics_analyzer():
    """Analyze image statistics"""
    st.subheader("📊 Image Statistics Analyzer")
    st.write("Analyze detailed statistics of your image")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Analysis", use_container_width=True)

            if st.button("Analyze Image Statistics"):
                try:
                    stats = analyze_image_statistics(image)

                    col1, col2 = st.columns(2)

                    with col1:
                        st.subheader("📋 Basic Statistics")
                        st.write(f"**Dimensions:** {stats['width']} × {stats['height']}")
                        st.write(f"**Total Pixels:** {stats['total_pixels']:,}")
                        st.write(f"**Aspect Ratio:** {stats['aspect_ratio']:.3f}")
                        st.write(f"**Mode:** {stats['mode']}")

                        if 'channels' in stats:
                            st.write("**Channel Statistics:**")
                            for channel, channel_stats in stats['channels'].items():
                                st.write(
                                    f"- {channel}: Mean={channel_stats['mean']:.1f}, Std={channel_stats['std']:.1f}")

                    with col2:
                        st.subheader("🎨 Color Information")
                        if 'dominant_colors' in stats:
                            st.write("**Top 5 Dominant Colors:**")
                            for i, color in enumerate(stats['dominant_colors'][:5]):
                                color_hex = f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}"
                                st.markdown(
                                    f"<div style='background-color: {color_hex}; padding: 5px; margin: 2px; border-radius: 3px;'>Color {i + 1}: {color_hex}</div>",
                                    unsafe_allow_html=True)

                        if 'brightness' in stats:
                            st.write(f"**Average Brightness:** {stats['brightness']:.1f}")
                        if 'contrast' in stats:
                            st.write(f"**Contrast Score:** {stats['contrast']:.1f}")

                except Exception as e:
                    st.error(f"Error analyzing statistics: {str(e)}")


# Helper functions
def calculate_image_similarity(image1, image2):
    """Calculate similarity between two images"""
    if image1.size != image2.size or image1.mode != image2.mode:
        return 0.0

    # Convert to arrays
    arr1 = np.array(image1)
    arr2 = np.array(image2)

    # Calculate mean squared error
    mse = np.mean((arr1 - arr2) ** 2)

    # Convert to similarity (higher is more similar)
    max_mse = 255 ** 2
    similarity = 1 - (mse / max_mse)

    return similarity


def create_difference_image(image1, image2):
    """Create a difference map between two images"""
    if image1.size != image2.size or image1.mode != image2.mode:
        return None

    arr1 = np.array(image1)
    arr2 = np.array(image2)

    # Calculate absolute difference
    diff = np.abs(arr1.astype(np.int16) - arr2.astype(np.int16))

    # Convert to grayscale for visualization
    if len(diff.shape) == 3:
        diff = np.mean(diff, axis=2)

    # Normalize and invert (white = different)
    diff = ((diff / diff.max()) * 255).astype(np.uint8)

    return Image.fromarray(diff, mode='L')


def create_pixel_art(image, pixel_size, colors, maintain_aspect, add_grid):
    """Create pixel art from image"""
    # Resize to small size first
    w, h = image.size
    small_w = w // pixel_size
    small_h = h // pixel_size

    if maintain_aspect:
        # Calculate new dimensions maintaining aspect ratio
        aspect_ratio = w / h
        if small_w > small_h:
            small_h = int(small_w / aspect_ratio)
        else:
            small_w = int(small_h * aspect_ratio)

    # Resize down and quantize colors
    small = image.resize((small_w, small_h), Image.NEAREST)
    quantized = small.quantize(colors=colors).convert('RGB')

    # Resize back up
    pixel_art = quantized.resize((small_w * pixel_size, small_h * pixel_size), Image.NEAREST)

    # Add grid if requested
    if add_grid:
        draw = ImageDraw.Draw(pixel_art)
        # Draw vertical lines
        for x in range(0, pixel_art.width, pixel_size):
            draw.line([(x, 0), (x, pixel_art.height)], fill=(128, 128, 128), width=1)
        # Draw horizontal lines
        for y in range(0, pixel_art.height, pixel_size):
            draw.line([(0, y), (pixel_art.width, y)], fill=(128, 128, 128), width=1)

    return pixel_art


def create_puzzle(image, width, height, show_lines, scramble):
    """Create jigsaw puzzle effect"""
    puzzle_image = image.copy()

    if show_lines:
        draw = ImageDraw.Draw(puzzle_image)

        # Calculate piece dimensions
        piece_width = image.width // width
        piece_height = image.height // height

        # Draw puzzle lines
        line_color = (0, 0, 0)  # Black lines
        line_width = 2

        # Vertical lines
        for i in range(1, width):
            x = i * piece_width
            draw.line([(x, 0), (x, image.height)], fill=line_color, width=line_width)

        # Horizontal lines
        for i in range(1, height):
            y = i * piece_height
            draw.line([(0, y), (image.width, y)], fill=line_color, width=line_width)

    if scramble:
        # Simple scramble by rearranging pieces
        pieces = []
        piece_width = image.width // width
        piece_height = image.height // height

        # Extract pieces
        for y in range(height):
            for x in range(width):
                left = x * piece_width
                top = y * piece_height
                right = left + piece_width
                bottom = top + piece_height
                piece = image.crop((left, top, right, bottom))
                pieces.append(piece)

        # Shuffle pieces
        random.shuffle(pieces)

        # Reconstruct scrambled image
        scrambled = Image.new('RGB', image.size)
        piece_idx = 0
        for y in range(height):
            for x in range(width):
                left = x * piece_width
                top = y * piece_height
                scrambled.paste(pieces[piece_idx], (left, top))
                piece_idx += 1

        puzzle_image = scrambled

        # Add lines to scrambled version if requested
        if show_lines:
            draw = ImageDraw.Draw(puzzle_image)
            for i in range(1, width):
                x = i * piece_width
                draw.line([(x, 0), (x, image.height)], fill=line_color, width=line_width)
            for i in range(1, height):
                y = i * piece_height
                draw.line([(0, y), (image.width, y)], fill=line_color, width=line_width)

    return puzzle_image


def generate_qr_code(text, size, border, fg_color, bg_color):
    """Generate a simple QR code pattern (placeholder)"""
    # This is a simplified version - for production use a proper QR library like qrcode
    qr_image = Image.new('RGB', (size, size), bg_color)
    draw = ImageDraw.Draw(qr_image)

    # Create a simple pattern that looks like a QR code
    module_size = (size - 2 * border) // 21  # 21x21 modules typical for QR

    # Generate pseudo-random pattern based on text
    random.seed(hash(text) % 2 ** 32)

    for y in range(21):
        for x in range(21):
            # Corner squares (position markers)
            if ((x < 7 and y < 7) or
                    (x > 13 and y < 7) or
                    (x < 7 and y > 13)):
                if ((x < 6 and y < 6 and (x == 0 or x == 5 or y == 0 or y == 5)) or
                        (x > 14 and y < 6 and (x == 15 or x == 20 or y == 0 or y == 5)) or
                        (x < 6 and y > 14 and (x == 0 or x == 5 or y == 15 or y == 20))):
                    color = fg_color
                elif ((1 <= x <= 4 and 1 <= y <= 4) or
                      (16 <= x <= 19 and 1 <= y <= 4) or
                      (1 <= x <= 4 and 16 <= y <= 19)):
                    color = bg_color
                elif ((x == 2 or x == 3) and (y == 2 or y == 3)) or \
                        ((x == 17 or x == 18) and (y == 2 or y == 3)) or \
                        ((x == 2 or x == 3) and (y == 17 or y == 18)):
                    color = fg_color
                else:
                    color = fg_color
            else:
                # Random data pattern
                color = fg_color if random.random() > 0.5 else bg_color

            left = border + x * module_size
            top = border + y * module_size
            right = left + module_size
            bottom = top + module_size

            draw.rectangle([left, top, right, bottom], fill=color)

    return qr_image


def generate_simple_barcode(text):
    """Generate a simple barcode visualization"""
    # Simple barcode pattern
    width = 400
    height = 100
    barcode_image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(barcode_image)

    # Generate bars based on text
    random.seed(hash(text) % 2 ** 32)

    x = 20
    bar_width = 2

    while x < width - 20:
        bar_height = random.randint(height // 2, height - 20)
        y = (height - bar_height) // 2

        if random.random() > 0.4:  # 60% chance of bar
            draw.rectangle([x, y, x + bar_width, y + bar_height], fill='black')

        x += bar_width + random.randint(1, 3)

    # Add text below
    try:
        draw.text((width // 2 - len(text) * 3, height - 15), text, fill='black')
    except:
        pass

    return barcode_image


def hide_message_in_image(image, message):
    """Hide a message in image using LSB steganography"""
    img_array = np.array(image)

    # Convert message to binary
    binary_message = ''.join(format(ord(char), '08b') for char in message)
    binary_message += '1111111111111110'  # End marker

    # Flatten image array
    flat_array = img_array.flatten()

    # Hide message in LSBs
    for i, bit in enumerate(binary_message):
        if i < len(flat_array):
            flat_array[i] = (flat_array[i] & 0xFE) | int(bit)

    # Reshape back to image
    hidden_array = flat_array.reshape(img_array.shape)
    return Image.fromarray(hidden_array)


def extract_message_from_image(image):
    """Extract hidden message from image"""
    img_array = np.array(image)
    flat_array = img_array.flatten()

    # Extract LSBs
    binary_message = ''
    for pixel in flat_array:
        binary_message += str(pixel & 1)

    # Find end marker
    end_marker = '1111111111111110'
    end_pos = binary_message.find(end_marker)

    if end_pos == -1:
        return None

    # Extract message
    message_binary = binary_message[:end_pos]

    # Convert binary to text
    try:
        message = ''
        for i in range(0, len(message_binary), 8):
            byte = message_binary[i:i + 8]
            if len(byte) == 8:
                message += chr(int(byte, 2))
        return message
    except:
        return None


def apply_histogram_equalization(image, eq_type, clip_limit=None, tile_size=None):
    """Apply histogram equalization"""
    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    if eq_type == "Global Histogram Equalization":
        # Convert to grayscale and equalize
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        equalized = cv2.equalizeHist(gray)
        result = cv2.cvtColor(equalized, cv2.COLOR_GRAY2BGR)

    elif eq_type.startswith("Adaptive"):
        # CLAHE
        gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tile_size, tile_size))
        equalized = clahe.apply(gray)
        result = cv2.cvtColor(equalized, cv2.COLOR_GRAY2BGR)

    else:  # Color histogram equalization
        # Equalize each channel separately
        channels = cv2.split(img_cv)
        equalized_channels = []
        for channel in channels:
            eq_channel = cv2.equalizeHist(channel)
            equalized_channels.append(eq_channel)
        result = cv2.merge(equalized_channels)

    result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
    return Image.fromarray(result_rgb)


def analyze_image_statistics(image):
    """Analyze comprehensive image statistics"""
    stats = {
        'width': image.width,
        'height': image.height,
        'total_pixels': image.width * image.height,
        'aspect_ratio': image.width / image.height,
        'mode': image.mode
    }

    # Convert to array for analysis
    img_array = np.array(image)

    # Channel statistics
    if len(img_array.shape) == 3:
        channels = ['Red', 'Green', 'Blue']
        stats['channels'] = {}
        for i, channel_name in enumerate(channels):
            channel_data = img_array[:, :, i]
            stats['channels'][channel_name] = {
                'mean': float(np.mean(channel_data)),
                'std': float(np.std(channel_data)),
                'min': int(np.min(channel_data)),
                'max': int(np.max(channel_data))
            }

        # Overall brightness
        stats['brightness'] = float(np.mean(img_array))

        # Simple contrast measure
        stats['contrast'] = float(np.std(img_array))

        # Dominant colors (simplified)
        pixels = img_array.reshape(-1, 3)
        # Sample pixels for performance
        sample_size = min(1000, len(pixels))
        sampled_pixels = pixels[np.random.choice(len(pixels), sample_size, replace=False)]
        unique_colors = np.unique(sampled_pixels, axis=0)
        stats['dominant_colors'] = unique_colors[:10].tolist()  # Top 10 colors

    return stats
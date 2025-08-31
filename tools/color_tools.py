import streamlit as st
from PIL import Image, ImageDraw
import numpy as np
import colorsys
from sklearn.cluster import KMeans
from utils.image_utils import load_image_from_upload, create_download_button, display_image_comparison
import matplotlib.pyplot as plt
import io


def show_color_tools():
    st.title("🌈 Color Tools")
    st.markdown("Analyze, extract, and manipulate colors in images.")

    # Tool selection
    tool_options = [
        "Color Palette Extraction",
        "Gradient Creator",
        "Color Replacement",
        "Histogram Analysis",
        "Color Blindness Simulation",
        "Color Picker & Eyedropper",
        "Color Harmonies",
        "Color Temperature Adjustment",
        "Selective Color Adjustment",
        "Color Quantization"
    ]

    selected_tool = st.selectbox("Select Color Tool:", tool_options)
    st.markdown("---")

    if selected_tool == "Color Palette Extraction":
        color_palette_extraction()
    elif selected_tool == "Gradient Creator":
        gradient_creator()
    elif selected_tool == "Color Replacement":
        color_replacement()
    elif selected_tool == "Histogram Analysis":
        histogram_analysis()
    elif selected_tool == "Color Blindness Simulation":
        color_blindness_simulation()
    elif selected_tool == "Color Picker & Eyedropper":
        color_picker_eyedropper()
    elif selected_tool == "Color Harmonies":
        color_harmonies()
    elif selected_tool == "Color Temperature Adjustment":
        color_temperature_adjustment()
    elif selected_tool == "Selective Color Adjustment":
        selective_color_adjustment()
    elif selected_tool == "Color Quantization":
        color_quantization()


def color_palette_extraction():
    st.subheader("Color Palette Extraction")
    st.write("Extract dominant colors from images to create color palettes")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Palette extraction options
            col1, col2 = st.columns(2)
            with col1:
                num_colors = st.slider("Number of colors:", 2, 20, 8)
                method = st.selectbox("Extraction Method:", ["K-Means", "Most Frequent", "Median Cut"])

            with col2:
                show_percentages = st.checkbox("Show color percentages", value=True)
                palette_format = st.selectbox("Palette Format:", ["Horizontal", "Vertical", "Grid"])

            if st.button("Extract Palette"):
                palette_colors, percentages = extract_color_palette(image, num_colors, method)

                # Display palette
                palette_image = create_palette_image(palette_colors, percentages if show_percentages else None,
                                                     palette_format)
                st.image(palette_image, caption="Extracted Color Palette", use_column_width=True)

                # Display color information
                st.subheader("Color Information")
                for i, (color, percentage) in enumerate(zip(palette_colors, percentages)):
                    col1, col2, col3 = st.columns([1, 2, 3])

                    with col1:
                        # Create color swatch
                        swatch = Image.new('RGB', (50, 50), color)
                        st.image(swatch, width=50)

                    with col2:
                        hex_color = "#{:02x}{:02x}{:02x}".format(*color)
                        st.write(f"**Color {i + 1}**")
                        st.write(f"Hex: {hex_color}")
                        st.write(f"RGB: {color}")

                    with col3:
                        if show_percentages:
                            st.write(f"**Percentage: {percentage:.1f}%**")
                        # HSV values
                        hsv = colorsys.rgb_to_hsv(color[0] / 255, color[1] / 255, color[2] / 255)
                        st.write(f"HSV: ({hsv[0] * 360:.0f}°, {hsv[1] * 100:.0f}%, {hsv[2] * 100:.0f}%)")

                # Download options
                create_download_button(palette_image, "color_palette", "PNG")


def extract_color_palette(image, num_colors, method):
    """Extract color palette using specified method"""
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')

    # Resize for faster processing
    image_small = image.resize((100, 100))
    data = np.array(image_small)
    pixels = data.reshape(-1, 3)

    if method == "K-Means":
        kmeans = KMeans(n_clusters=num_colors, random_state=42, n_init=10)
        kmeans.fit(pixels)
        colors = kmeans.cluster_centers_.astype(int)

        # Calculate percentages
        labels = kmeans.labels_
        percentages = []
        for i in range(num_colors):
            percentage = np.sum(labels == i) / len(labels) * 100
            percentages.append(percentage)

        # Sort by percentage
        sorted_indices = np.argsort(percentages)[::-1]
        colors = colors[sorted_indices]
        percentages = np.array(percentages)[sorted_indices]

    elif method == "Most Frequent":
        # Find most frequent colors
        unique_colors, counts = np.unique(pixels, axis=0, return_counts=True)
        sorted_indices = np.argsort(counts)[::-1]

        colors = unique_colors[sorted_indices[:num_colors]]
        total_pixels = len(pixels)
        percentages = (counts[sorted_indices[:num_colors]] / total_pixels * 100)

    else:  # Median Cut
        colors, percentages = median_cut_palette(pixels, num_colors)

    return [tuple(color) for color in colors], percentages.tolist()


def median_cut_palette(pixels, num_colors):
    """Extract palette using median cut algorithm"""

    def median_cut(pixels, depth):
        if depth == 0 or len(pixels) == 0:
            return [np.mean(pixels, axis=0).astype(int)]

        # Find the channel with the greatest range
        ranges = np.max(pixels, axis=0) - np.min(pixels, axis=0)
        channel = np.argmax(ranges)

        # Sort by the selected channel
        pixels_sorted = pixels[pixels[:, channel].argsort()]

        # Split at median
        median_idx = len(pixels_sorted) // 2

        # Recursively apply median cut
        left_colors = median_cut(pixels_sorted[:median_idx], depth - 1)
        right_colors = median_cut(pixels_sorted[median_idx:], depth - 1)

        return left_colors + right_colors

    # Calculate depth needed for num_colors
    depth = int(np.log2(num_colors))
    colors = median_cut(pixels, depth)

    # Pad with duplicates if needed
    while len(colors) < num_colors:
        colors.append(colors[-1])

    colors = colors[:num_colors]

    # Calculate percentages (simplified)
    percentages = [100.0 / len(colors)] * len(colors)

    return np.array(colors), np.array(percentages)


def create_palette_image(colors, percentages, format_type, width=600, height=100):
    """Create visual palette image"""
    if format_type == "Horizontal":
        palette = Image.new('RGB', (width, height))
        draw = ImageDraw.Draw(palette)

        if percentages:
            # Use percentages for width
            x = 0
            for i, (color, percentage) in enumerate(zip(colors, percentages)):
                segment_width = int(width * percentage / 100)
                draw.rectangle([x, 0, x + segment_width, height], fill=color)
                x += segment_width
        else:
            # Equal segments
            segment_width = width // len(colors)
            for i, color in enumerate(colors):
                x = i * segment_width
                draw.rectangle([x, 0, x + segment_width, height], fill=color)

    elif format_type == "Vertical":
        palette = Image.new('RGB', (height, width))
        draw = ImageDraw.Draw(palette)

        if percentages:
            y = 0
            for i, (color, percentage) in enumerate(zip(colors, percentages)):
                segment_height = int(width * percentage / 100)
                draw.rectangle([0, y, height, y + segment_height], fill=color)
                y += segment_height
        else:
            segment_height = width // len(colors)
            for i, color in enumerate(colors):
                y = i * segment_height
                draw.rectangle([0, y, height, y + segment_height], fill=color)

    else:  # Grid
        cols = int(np.sqrt(len(colors)))
        rows = (len(colors) + cols - 1) // cols
        cell_width = width // cols
        cell_height = height // rows

        palette = Image.new('RGB', (width, height))
        draw = ImageDraw.Draw(palette)

        for i, color in enumerate(colors):
            row = i // cols
            col = i % cols
            x1 = col * cell_width
            y1 = row * cell_height
            x2 = x1 + cell_width
            y2 = y1 + cell_height
            draw.rectangle([x1, y1, x2, y2], fill=color)

    return palette


def gradient_creator():
    st.subheader("Gradient Creator")
    st.write("Create smooth color gradients")

    # Gradient settings
    col1, col2 = st.columns(2)
    with col1:
        width = st.number_input("Width:", min_value=100, value=600)
        height = st.number_input("Height:", min_value=100, value=400)

    with col2:
        direction = st.selectbox("Direction:", ["Horizontal", "Vertical", "Diagonal", "Radial"])
        gradient_type = st.selectbox("Type:", ["Linear", "Smooth", "Hard"])

    # Color selection
    st.subheader("Colors")
    num_stops = st.slider("Number of color stops:", 2, 10, 2)

    colors = []
    for i in range(num_stops):
        color = st.color_picker(f"Color {i + 1}:",
                                f"#{hex(int(255 * i / (num_stops - 1)))[2:].zfill(2)}0000" if i == 0 else f"#0000{hex(int(255 * i / (num_stops - 1)))[2:].zfill(2)}")
        colors.append(color)

    if st.button("Create Gradient"):
        gradient = create_gradient(width, height, colors, direction, gradient_type)
        st.image(gradient, caption="Generated Gradient", use_column_width=True)
        create_download_button(gradient, "gradient", "PNG")


def create_gradient(width, height, colors, direction, gradient_type):
    """Create gradient image"""
    # Convert hex colors to RGB
    rgb_colors = []
    for color in colors:
        rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
        rgb_colors.append(rgb)

    gradient = Image.new('RGB', (width, height))

    if direction == "Horizontal":
        for x in range(width):
            # Calculate color at this position
            pos = x / (width - 1)
            color = interpolate_colors(rgb_colors, pos)

            for y in range(height):
                gradient.putpixel((x, y), color)

    elif direction == "Vertical":
        for y in range(height):
            pos = y / (height - 1)
            color = interpolate_colors(rgb_colors, pos)

            for x in range(width):
                gradient.putpixel((x, y), color)

    elif direction == "Diagonal":
        for y in range(height):
            for x in range(width):
                pos = (x + y) / (width + height - 2)
                color = interpolate_colors(rgb_colors, pos)
                gradient.putpixel((x, y), color)

    else:  # Radial
        center_x, center_y = width // 2, height // 2
        max_distance = np.sqrt(center_x ** 2 + center_y ** 2)

        for y in range(height):
            for x in range(width):
                distance = np.sqrt((x - center_x) ** 2 + (y - center_y) ** 2)
                pos = min(1.0, distance / max_distance)
                color = interpolate_colors(rgb_colors, pos)
                gradient.putpixel((x, y), color)

    return gradient


def interpolate_colors(colors, position):
    """Interpolate between multiple colors at given position (0-1)"""
    if position <= 0:
        return colors[0]
    if position >= 1:
        return colors[-1]

    # Find which segment we're in
    segment_size = 1.0 / (len(colors) - 1)
    segment = int(position / segment_size)

    if segment >= len(colors) - 1:
        return colors[-1]

    # Local position within segment
    local_pos = (position - segment * segment_size) / segment_size

    # Interpolate between two colors
    color1 = colors[segment]
    color2 = colors[segment + 1]

    r = int(color1[0] + (color2[0] - color1[0]) * local_pos)
    g = int(color1[1] + (color2[1] - color1[1]) * local_pos)
    b = int(color1[2] + (color2[2] - color1[2]) * local_pos)

    return (r, g, b)


def color_replacement():
    st.subheader("Color Replacement")
    st.write("Replace specific colors in images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            col1, col2 = st.columns(2)
            with col1:
                source_color = st.color_picker("Color to Replace:", "#FF0000")
                tolerance = st.slider("Tolerance:", 0, 100, 30)

            with col2:
                target_color = st.color_picker("New Color:", "#00FF00")
                feather = st.slider("Feather/Smoothing:", 0, 10, 2)

            if st.button("Replace Color"):
                result = replace_color(image, source_color, target_color, tolerance, feather)
                display_image_comparison(image, result, "Original", "Color Replaced")
                create_download_button(result, "color_replaced")


def replace_color(image, source_color_hex, target_color_hex, tolerance, feather):
    """Replace color in image with tolerance"""
    # Convert to RGB
    if image.mode != 'RGB':
        image = image.convert('RGB')

    # Convert hex to RGB
    source_rgb = tuple(int(source_color_hex[i:i + 2], 16) for i in (1, 3, 5))
    target_rgb = tuple(int(target_color_hex[i:i + 2], 16) for i in (1, 3, 5))

    # Convert to numpy array
    img_array = np.array(image)

    # Calculate color distance for each pixel
    distances = np.sqrt(np.sum((img_array - source_rgb) ** 2, axis=2))

    # Create mask based on tolerance
    max_distance = tolerance * 4.41  # Scale tolerance (max distance for RGB is ~441)
    mask = distances <= max_distance

    # Apply feathering
    if feather > 0:
        from scipy import ndimage
        mask_float = mask.astype(float)
        mask_blurred = ndimage.gaussian_filter(mask_float, sigma=feather)

        # Blend colors based on mask
        result_array = img_array.copy().astype(float)
        for i in range(3):
            result_array[:, :, i] = (
                    img_array[:, :, i] * (1 - mask_blurred) +
                    target_rgb[i] * mask_blurred
            )
        result_array = np.clip(result_array, 0, 255).astype(np.uint8)
    else:
        # Simple replacement
        result_array = img_array.copy()
        result_array[mask] = target_rgb

    return Image.fromarray(result_array)


def histogram_analysis():
    st.subheader("Histogram Analysis")
    st.write("Analyze color distribution in images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            col1, col2 = st.columns([1, 1])

            with col1:
                st.image(image, caption="Original Image", use_column_width=True)

            with col2:
                # Display image statistics
                st.subheader("Image Statistics")
                img_array = np.array(image.convert('RGB'))

                st.write(f"**Dimensions:** {image.width} × {image.height}")
                st.write(f"**Mode:** {image.mode}")

                # Calculate basic statistics
                if len(img_array.shape) == 3:
                    for i, channel in enumerate(['Red', 'Green', 'Blue']):
                        channel_data = img_array[:, :, i].flatten()
                        st.write(f"**{channel} Channel:**")
                        st.write(f"  Mean: {np.mean(channel_data):.1f}")
                        st.write(f"  Std Dev: {np.std(channel_data):.1f}")
                        st.write(f"  Min: {np.min(channel_data)}")
                        st.write(f"  Max: {np.max(channel_data)}")
                        st.write("")

            # Create histogram
            if st.button("Generate Histogram"):
                hist_image = create_histogram_image(image)
                st.image(hist_image, caption="Color Histogram", use_column_width=True)
                create_download_button(hist_image, "histogram", "PNG")


def create_histogram_image(image):
    """Create histogram visualization"""
    # Convert to RGB
    if image.mode != 'RGB':
        image = image.convert('RGB')

    img_array = np.array(image)

    # Create matplotlib figure
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

    # RGB Histogram
    colors = ['red', 'green', 'blue']
    for i, color in enumerate(colors):
        channel_data = img_array[:, :, i].flatten()
        ax1.hist(channel_data, bins=256, color=color, alpha=0.7, range=(0, 255))

    ax1.set_title('RGB Histogram')
    ax1.set_xlabel('Pixel Value')
    ax1.set_ylabel('Frequency')
    ax1.set_xlim(0, 255)
    ax1.legend(['Red', 'Green', 'Blue'])

    # Combined histogram
    combined_data = img_array.flatten()
    ax2.hist(combined_data, bins=256, color='gray', alpha=0.7, range=(0, 255))
    ax2.set_title('Combined Intensity Histogram')
    ax2.set_xlabel('Pixel Value')
    ax2.set_ylabel('Frequency')
    ax2.set_xlim(0, 255)

    plt.tight_layout()

    # Convert to PIL Image
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    hist_image = Image.open(buf)
    plt.close()

    return hist_image


def color_blindness_simulation():
    st.subheader("Color Blindness Simulation")
    st.write("Simulate how images appear to people with color vision deficiencies")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            # Color blindness types
            cb_type = st.selectbox("Color Vision Deficiency Type:", [
                "Protanopia (Red-blind)",
                "Deuteranopia (Green-blind)",
                "Tritanopia (Blue-blind)",
                "Protanomaly (Red-weak)",
                "Deuteranomaly (Green-weak)",
                "Tritanomaly (Blue-weak)",
                "Monochromacy (Complete color blindness)"
            ])

            if st.button("Simulate Color Blindness"):
                simulated = simulate_colorblindness(image, cb_type)
                display_image_comparison(image, simulated, "Original", f"Simulated: {cb_type}")
                create_download_button(simulated, "colorblind_simulation")


def simulate_colorblindness(image, cb_type):
    """Simulate color blindness effects"""
    # Convert to RGB
    if image.mode != 'RGB':
        image = image.convert('RGB')

    img_array = np.array(image).astype(float) / 255.0

    # Color transformation matrices for different types of color blindness
    if cb_type == "Protanopia (Red-blind)":
        # Remove red sensitivity
        transform_matrix = np.array([
            [0.567, 0.433, 0],
            [0.558, 0.442, 0],
            [0, 0.242, 0.758]
        ])
    elif cb_type == "Deuteranopia (Green-blind)":
        # Remove green sensitivity
        transform_matrix = np.array([
            [0.625, 0.375, 0],
            [0.7, 0.3, 0],
            [0, 0.3, 0.7]
        ])
    elif cb_type == "Tritanopia (Blue-blind)":
        # Remove blue sensitivity
        transform_matrix = np.array([
            [0.95, 0.05, 0],
            [0, 0.433, 0.567],
            [0, 0.475, 0.525]
        ])
    elif cb_type == "Protanomaly (Red-weak)":
        # Reduced red sensitivity
        transform_matrix = np.array([
            [0.817, 0.183, 0],
            [0.333, 0.667, 0],
            [0, 0.125, 0.875]
        ])
    elif cb_type == "Deuteranomaly (Green-weak)":
        # Reduced green sensitivity
        transform_matrix = np.array([
            [0.8, 0.2, 0],
            [0.258, 0.742, 0],
            [0, 0.142, 0.858]
        ])
    elif cb_type == "Tritanomaly (Blue-weak)":
        # Reduced blue sensitivity
        transform_matrix = np.array([
            [0.967, 0.033, 0],
            [0, 0.733, 0.267],
            [0, 0.183, 0.817]
        ])
    else:  # Monochromacy
        # Convert to grayscale using luminance weights
        transform_matrix = np.array([
            [0.299, 0.587, 0.114],
            [0.299, 0.587, 0.114],
            [0.299, 0.587, 0.114]
        ])

    # Apply transformation
    result_array = np.dot(img_array, transform_matrix.T)
    result_array = np.clip(result_array * 255, 0, 255).astype(np.uint8)

    return Image.fromarray(result_array)


def color_picker_eyedropper():
    st.subheader("Color Picker & Eyedropper")
    st.write("Pick colors from images and get detailed color information")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Click on the image to pick colors (coordinates shown below)",
                     use_column_width=True)

            st.write("**Instructions:** In a real application, this would allow clicking on the image to pick colors.")
            st.write("For demonstration, enter coordinates manually:")

            col1, col2 = st.columns(2)
            with col1:
                x_coord = st.number_input("X coordinate:", min_value=0, max_value=image.width - 1,
                                          value=image.width // 2)
            with col2:
                y_coord = st.number_input("Y coordinate:", min_value=0, max_value=image.height - 1,
                                          value=image.height // 2)

            if st.button("Pick Color at Coordinates"):
                picked_color = pick_color_at_coordinates(image, x_coord, y_coord)
                display_color_info(picked_color)


def pick_color_at_coordinates(image, x, y):
    """Pick color at specified coordinates"""
    if image.mode != 'RGB':
        image = image.convert('RGB')

    return image.getpixel((x, y))


def display_color_info(color):
    """Display detailed color information"""
    col1, col2, col3 = st.columns([1, 2, 2])

    with col1:
        # Color swatch
        swatch = Image.new('RGB', (100, 100), color)
        st.image(swatch, caption="Picked Color", width=100)

    with col2:
        st.write("**RGB Values:**")
        st.write(f"Red: {color[0]}")
        st.write(f"Green: {color[1]}")
        st.write(f"Blue: {color[2]}")

        hex_color = "#{:02x}{:02x}{:02x}".format(*color)
        st.write(f"**Hex:** {hex_color}")

    with col3:
        # Convert to other color spaces
        r, g, b = [c / 255.0 for c in color]

        # HSV
        hsv = colorsys.rgb_to_hsv(r, g, b)
        st.write("**HSV Values:**")
        st.write(f"Hue: {hsv[0] * 360:.0f}°")
        st.write(f"Saturation: {hsv[1] * 100:.0f}%")
        st.write(f"Value: {hsv[2] * 100:.0f}%")

        # HSL
        hsl = colorsys.rgb_to_hls(r, g, b)
        st.write("**HSL Values:**")
        st.write(f"Hue: {hsl[0] * 360:.0f}°")
        st.write(f"Saturation: {hsl[1] * 100:.0f}%")
        st.write(f"Lightness: {hsl[2] * 100:.0f}%")


def color_harmonies():
    st.subheader("Color Harmonies")
    st.write("Generate color harmonies based on color theory")

    base_color = st.color_picker("Base Color:", "#3498DB")
    harmony_type = st.selectbox("Harmony Type:", [
        "Complementary",
        "Triadic",
        "Analogous",
        "Split Complementary",
        "Tetradic",
        "Monochromatic"
    ])

    if st.button("Generate Harmony"):
        harmony_colors = generate_color_harmony(base_color, harmony_type)

        # Display harmony
        harmony_image = create_palette_image(harmony_colors, None, "Horizontal", 600, 100)
        st.image(harmony_image, caption=f"{harmony_type} Color Harmony", use_column_width=True)

        # Display individual colors
        cols = st.columns(len(harmony_colors))
        for i, (color, col) in enumerate(zip(harmony_colors, cols)):
            with col:
                swatch = Image.new('RGB', (100, 100), color)
                st.image(swatch, width=100)
                hex_color = "#{:02x}{:02x}{:02x}".format(*color)
                st.write(hex_color)

        create_download_button(harmony_image, "color_harmony", "PNG")


def generate_color_harmony(base_color_hex, harmony_type):
    """Generate color harmony based on color theory"""
    # Convert base color to RGB and HSV
    base_rgb = tuple(int(base_color_hex[i:i + 2], 16) for i in (1, 3, 5))
    base_hsv = colorsys.rgb_to_hsv(base_rgb[0] / 255, base_rgb[1] / 255, base_rgb[2] / 255)

    colors = [base_rgb]

    if harmony_type == "Complementary":
        # 180 degrees opposite
        comp_h = (base_hsv[0] + 0.5) % 1.0
        comp_rgb = colorsys.hsv_to_rgb(comp_h, base_hsv[1], base_hsv[2])
        colors.append(tuple(int(c * 255) for c in comp_rgb))

    elif harmony_type == "Triadic":
        # 120 degrees apart
        for offset in [1 / 3, 2 / 3]:
            new_h = (base_hsv[0] + offset) % 1.0
            new_rgb = colorsys.hsv_to_rgb(new_h, base_hsv[1], base_hsv[2])
            colors.append(tuple(int(c * 255) for c in new_rgb))

    elif harmony_type == "Analogous":
        # Adjacent colors (30 degrees apart)
        for offset in [-1 / 12, 1 / 12, 2 / 12]:
            new_h = (base_hsv[0] + offset) % 1.0
            new_rgb = colorsys.hsv_to_rgb(new_h, base_hsv[1], base_hsv[2])
            colors.append(tuple(int(c * 255) for c in new_rgb))

    elif harmony_type == "Split Complementary":
        # Base + two colors adjacent to complement
        comp_h = (base_hsv[0] + 0.5) % 1.0
        for offset in [-1 / 12, 1 / 12]:
            new_h = (comp_h + offset) % 1.0
            new_rgb = colorsys.hsv_to_rgb(new_h, base_hsv[1], base_hsv[2])
            colors.append(tuple(int(c * 255) for c in new_rgb))

    elif harmony_type == "Tetradic":
        # 90 degrees apart
        for offset in [0.25, 0.5, 0.75]:
            new_h = (base_hsv[0] + offset) % 1.0
            new_rgb = colorsys.hsv_to_rgb(new_h, base_hsv[1], base_hsv[2])
            colors.append(tuple(int(c * 255) for c in new_rgb))

    else:  # Monochromatic
        # Same hue, different saturation and value
        for s_factor, v_factor in [(0.3, 0.9), (0.6, 0.7), (0.9, 0.5), (1.0, 0.3)]:
            new_s = min(1.0, base_hsv[1] * s_factor)
            new_v = min(1.0, base_hsv[2] * v_factor)
            new_rgb = colorsys.hsv_to_rgb(base_hsv[0], new_s, new_v)
            colors.append(tuple(int(c * 255) for c in new_rgb))

    return colors


def color_temperature_adjustment():
    st.subheader("Color Temperature Adjustment")
    st.write("Adjust the color temperature (warm/cool) of images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            col1, col2 = st.columns([1, 2])

            with col1:
                st.image(image, caption="Original", use_column_width=True)

            with col2:
                temperature = st.slider("Temperature:", -100, 100, 0)
                tint = st.slider("Tint (Magenta/Green):", -100, 100, 0)

                # Real-time preview
                if temperature != 0 or tint != 0:
                    adjusted = adjust_color_temperature(image, temperature, tint)
                    st.image(adjusted, caption="Adjusted", use_column_width=True)

                    if st.button("Apply Temperature Adjustment"):
                        create_download_button(adjusted, "temperature_adjusted")
                        st.success("Temperature adjustment applied!")


def adjust_color_temperature(image, temperature, tint):
    """Adjust color temperature and tint"""
    if image.mode != 'RGB':
        image = image.convert('RGB')

    img_array = np.array(image).astype(float)

    # Temperature adjustment (affects red-blue balance)
    temp_factor = temperature / 100.0
    if temp_factor > 0:  # Warmer (more red, less blue)
        img_array[:, :, 0] = np.clip(img_array[:, :, 0] + temp_factor * 30, 0, 255)
        img_array[:, :, 2] = np.clip(img_array[:, :, 2] - temp_factor * 15, 0, 255)
    else:  # Cooler (less red, more blue)
        img_array[:, :, 0] = np.clip(img_array[:, :, 0] + temp_factor * 15, 0, 255)
        img_array[:, :, 2] = np.clip(img_array[:, :, 2] - temp_factor * 30, 0, 255)

    # Tint adjustment (affects green-magenta balance)
    tint_factor = tint / 100.0
    if tint_factor > 0:  # More magenta (less green)
        img_array[:, :, 1] = np.clip(img_array[:, :, 1] - tint_factor * 20, 0, 255)
        img_array[:, :, 0] = np.clip(img_array[:, :, 0] + tint_factor * 10, 0, 255)
        img_array[:, :, 2] = np.clip(img_array[:, :, 2] + tint_factor * 10, 0, 255)
    else:  # More green
        img_array[:, :, 1] = np.clip(img_array[:, :, 1] - tint_factor * 20, 0, 255)

    return Image.fromarray(img_array.astype(np.uint8))


def selective_color_adjustment():
    st.subheader("Selective Color Adjustment")
    st.write("Adjust specific color ranges independently")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            # Color range selection
            color_range = st.selectbox("Select Color Range:", [
                "Reds", "Oranges", "Yellows", "Greens", "Cyans", "Blues", "Magentas"
            ])

            # Adjustment sliders
            col1, col2 = st.columns(2)
            with col1:
                hue_shift = st.slider("Hue Shift:", -180, 180, 0)
                saturation = st.slider("Saturation:", -100, 100, 0)

            with col2:
                lightness = st.slider("Lightness:", -100, 100, 0)
                range_width = st.slider("Selection Range:", 10, 120, 60)

            if st.button("Apply Selective Adjustment"):
                adjusted = apply_selective_color_adjustment(
                    image, color_range, hue_shift, saturation, lightness, range_width
                )
                display_image_comparison(image, adjusted, "Original", f"{color_range} Adjusted")
                create_download_button(adjusted, "selective_color_adjusted")


def apply_selective_color_adjustment(image, color_range, hue_shift, saturation, lightness, range_width):
    """Apply selective color adjustments to specific color ranges"""
    if image.mode != 'RGB':
        image = image.convert('RGB')

    img_array = np.array(image)

    # Convert to HSV for easier color range selection
    hsv_array = np.zeros_like(img_array, dtype=float)
    for y in range(img_array.shape[0]):
        for x in range(img_array.shape[1]):
            r, g, b = img_array[y, x] / 255.0
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            hsv_array[y, x] = [h * 360, s * 100, v * 100]

    # Define color range centers (in degrees)
    color_centers = {
        "Reds": 0,
        "Oranges": 30,
        "Yellows": 60,
        "Greens": 120,
        "Cyans": 180,
        "Blues": 240,
        "Magentas": 300
    }

    center_hue = color_centers[color_range]

    # Create mask for selected color range
    hues = hsv_array[:, :, 0]

    # Handle wrap-around for red
    if color_range == "Reds":
        mask = ((hues <= range_width / 2) | (hues >= 360 - range_width / 2))
    else:
        mask = np.abs(hues - center_hue) <= range_width / 2

    # Apply adjustments only to selected pixels
    result_hsv = hsv_array.copy()

    # Hue shift
    if hue_shift != 0:
        result_hsv[mask, 0] = (result_hsv[mask, 0] + hue_shift) % 360

    # Saturation adjustment
    if saturation != 0:
        sat_factor = 1 + saturation / 100.0
        result_hsv[mask, 1] = np.clip(result_hsv[mask, 1] * sat_factor, 0, 100)

    # Lightness adjustment
    if lightness != 0:
        light_factor = 1 + lightness / 100.0
        result_hsv[mask, 2] = np.clip(result_hsv[mask, 2] * light_factor, 0, 100)

    # Convert back to RGB
    result_array = np.zeros_like(img_array)
    for y in range(result_hsv.shape[0]):
        for x in range(result_hsv.shape[1]):
            h, s, v = result_hsv[y, x]
            r, g, b = colorsys.hsv_to_rgb(h / 360.0, s / 100.0, v / 100.0)
            result_array[y, x] = [int(r * 255), int(g * 255), int(b * 255)]

    return Image.fromarray(result_array.astype(np.uint8))


def color_quantization():
    st.subheader("Color Quantization")
    st.write("Reduce the number of colors in images for artistic effects")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original", use_column_width=True)

            col1, col2 = st.columns(2)
            with col1:
                num_colors = st.slider("Number of Colors:", 2, 64, 16)
                method = st.selectbox("Quantization Method:", ["K-Means", "Uniform", "Octree"])

            with col2:
                dithering = st.checkbox("Apply Dithering", value=False)
                preserve_edges = st.checkbox("Preserve Edges", value=True)

            if st.button("Quantize Colors"):
                quantized = quantize_colors(image, num_colors, method, dithering)
                display_image_comparison(image, quantized, "Original", f"Quantized ({num_colors} colors)")
                create_download_button(quantized, "color_quantized")


def quantize_colors(image, num_colors, method, dithering):
    """Reduce number of colors in image"""
    if image.mode != 'RGB':
        image = image.convert('RGB')

    if method == "K-Means":
        # Use K-means clustering
        img_array = np.array(image)
        data = img_array.reshape(-1, 3)

        kmeans = KMeans(n_clusters=num_colors, random_state=42, n_init=10)
        kmeans.fit(data)

        # Replace each pixel with its cluster center
        labels = kmeans.labels_
        centers = kmeans.cluster_centers_.astype(np.uint8)

        quantized_data = centers[labels]
        quantized_array = quantized_data.reshape(img_array.shape)

        return Image.fromarray(quantized_array)

    elif method == "Uniform":
        # Uniform quantization
        step = 256 // int(np.power(num_colors, 1 / 3))

        img_array = np.array(image)
        quantized_array = (img_array // step) * step
        quantized_array = np.clip(quantized_array, 0, 255)

        return Image.fromarray(quantized_array.astype(np.uint8))

    else:  # Octree
        # Use PIL's built-in quantization
        return image.quantize(colors=num_colors, method=Image.Quantize.MEDIANCUT)

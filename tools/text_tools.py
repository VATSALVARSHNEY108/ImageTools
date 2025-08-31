import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import io
import numpy as np
import cv2
from utils.image_utils import load_image_from_upload, create_download_button, display_image_comparison
from utils.gemini_utils import extract_image_text


def show_text_tools():
    """Display image text tools"""
    st.title("📄 Image Text Tools")
    st.markdown("Extract, analyze, and work with text in images")
    st.markdown("---")

    # Tool selection
    text_tools = [
        "OCR Text Extraction",
        "Text-to-Image Generator",
        "Text Overlay on Images",
        "Font Analysis",
        "Text Detection & Highlighting",
        "Multi-language OCR",
        "Business Card Scanner"
    ]

    selected_tool = st.selectbox("Select Text Tool:", text_tools)

    if selected_tool == "OCR Text Extraction":
        ocr_text_extraction()
    elif selected_tool == "Text-to-Image Generator":
        text_to_image_generator()
    elif selected_tool == "Text Overlay on Images":
        text_overlay_tool()
    elif selected_tool == "Font Analysis":
        font_analysis_tool()
    elif selected_tool == "Text Detection & Highlighting":
        text_detection_tool()
    elif selected_tool == "Multi-language OCR":
        multilang_ocr_tool()
    elif selected_tool == "Business Card Scanner":
        business_card_scanner()


def ocr_text_extraction():
    """OCR text extraction using AI"""
    st.subheader("🔤 OCR Text Extraction")
    st.write("Extract text from images using AI-powered OCR")

    uploaded_file = st.file_uploader("Choose an image with text",
                                     type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
                                     key="ocr_text_upload")

    if uploaded_file is not None:
        try:
            image = load_image_from_upload(uploaded_file)
            if image is None:
                st.error("Failed to load the uploaded image. Please try a different image.")
                return

            st.image(image, caption="Image for Text Extraction", use_container_width=True)

            if st.button("Extract Text", type="primary"):
                with st.spinner("Extracting text from image..."):
                    # Convert image to bytes
                    img_bytes = io.BytesIO()
                    image.save(img_bytes, format='JPEG')
                    img_bytes.seek(0)

                    # Extract text using Gemini AI
                    extracted_text = extract_image_text(img_bytes.getvalue())

                    st.subheader("📄 Extracted Text")
                    if "No text detected" in extracted_text or "Error" in extracted_text:
                        st.info(extracted_text)
                    else:
                        st.text_area("Extracted Text:", extracted_text, height=200)

                        # Download option
                        if extracted_text and not extracted_text.startswith("Error"):
                            st.download_button(
                                label="Download Text File",
                                data=extracted_text,
                                file_name="extracted_text.txt",
                                mime="text/plain"
                            )

        except Exception as e:
            st.error(f"Error extracting text: {str(e)}")


def text_to_image_generator():
    """Generate images with text"""
    st.subheader("📝 Text-to-Image Generator")
    st.write("Create images with custom text and styling")

    col1, col2 = st.columns(2)

    with col1:
        text_content = st.text_area("Enter your text:", height=100)
        font_size = st.slider("Font Size:", 12, 200, 48)

    with col2:
        text_color = st.color_picker("Text Color:", "#000000")
        bg_color = st.color_picker("Background Color:", "#FFFFFF")

    width = st.number_input("Image Width:", min_value=100, max_value=2000, value=800)
    height = st.number_input("Image Height:", min_value=100, max_value=2000, value=400)

    if st.button("Generate Text Image") and text_content:
        try:
            # Create image
            image = Image.new('RGB', (width, height), bg_color)
            draw = ImageDraw.Draw(image)

            # Try to use a system font
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
            except:
                font = ImageFont.load_default()

            # Get text size and center it
            bbox = draw.textbbox((0, 0), text_content, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]

            x = (width - text_width) // 2
            y = (height - text_height) // 2

            # Draw text
            draw.text((x, y), text_content, fill=text_color, font=font)

            st.image(image, caption="Generated Text Image", use_container_width=True)
            create_download_button(image, "text_image", "PNG")

        except Exception as e:
            st.error(f"Error generating text image: {str(e)}")


def text_overlay_tool():
    """Add text overlay to images"""
    st.subheader("🖼️ Text Overlay on Images")
    st.write("Add text overlays to your images")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            col1, col2 = st.columns(2)

            with col1:
                overlay_text = st.text_input("Text to overlay:")
                font_size = st.slider("Font Size:", 12, 200, 36)
                text_color = st.color_picker("Text Color:", "#FFFFFF")

            with col2:
                position = st.selectbox("Position:", ["Center", "Top Left", "Top Right", "Bottom Left", "Bottom Right"])
                add_shadow = st.checkbox("Add shadow")
                shadow_color = st.color_picker("Shadow Color:", "#000000") if add_shadow else None

            if st.button("Add Text Overlay") and overlay_text:
                try:
                    result_image = image.copy()
                    draw = ImageDraw.Draw(result_image)

                    # Try to load font
                    try:
                        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
                    except:
                        font = ImageFont.load_default()

                    # Calculate position
                    bbox = draw.textbbox((0, 0), overlay_text, font=font)
                    text_width = bbox[2] - bbox[0]
                    text_height = bbox[3] - bbox[1]

                    if position == "Center":
                        x = (result_image.width - text_width) // 2
                        y = (result_image.height - text_height) // 2
                    elif position == "Top Left":
                        x, y = 20, 20
                    elif position == "Top Right":
                        x = result_image.width - text_width - 20
                        y = 20
                    elif position == "Bottom Left":
                        x = 20
                        y = result_image.height - text_height - 20
                    else:  # Bottom Right
                        x = result_image.width - text_width - 20
                        y = result_image.height - text_height - 20

                    # Add shadow if requested
                    if add_shadow and shadow_color:
                        draw.text((x + 2, y + 2), overlay_text, fill=shadow_color, font=font)

                    # Add main text
                    draw.text((x, y), overlay_text, fill=text_color, font=font)

                    display_image_comparison(image, result_image, "Original", "With Text Overlay")
                    create_download_button(result_image, "text_overlay", "PNG")

                except Exception as e:
                    st.error(f"Error adding text overlay: {str(e)}")


def font_analysis_tool():
    """Analyze fonts in images"""
    st.subheader("🔍 Font Analysis")
    st.write("Analyze fonts and typography in images")

    uploaded_file = st.file_uploader("Choose an image with text", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Font Analysis", use_container_width=True)

            if st.button("Analyze Fonts"):
                st.info(
                    "Font analysis typically requires specialized libraries like OpenCV text detection or cloud APIs. This is a placeholder for font analysis functionality.")
                st.write("**Potential Font Analysis Features:**")
                st.write("- Font family detection")
                st.write("- Font size estimation")
                st.write("- Text style analysis (bold, italic)")
                st.write("- Character recognition accuracy")


def text_detection_tool():
    """Detect and highlight text regions"""
    st.subheader("🎯 Text Detection & Highlighting")
    st.write("Detect text regions and highlight them in images")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_container_width=True)

            highlight_color = st.color_picker("Highlight Color:", "#FFFF00")

            if st.button("Detect Text Regions"):
                try:
                    # Convert PIL to OpenCV
                    img_array = np.array(image)
                    img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)

                    # Use EAST text detector (simplified approach)
                    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)

                    # Apply text detection using contours as a simple approach
                    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
                    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                    result_image = image.copy()
                    draw = ImageDraw.Draw(result_image)

                    # Draw rectangles around potential text regions
                    text_regions_found = 0
                    for contour in contours:
                        x, y, w, h = cv2.boundingRect(contour)
                        # Filter based on aspect ratio and size
                        if w > 10 and h > 10 and w / h > 1.5 and w * h > 200:
                            draw.rectangle([x, y, x + w, y + h], outline=highlight_color, width=3)
                            text_regions_found += 1

                    if text_regions_found > 0:
                        display_image_comparison(image, result_image, "Original",
                                                 f"Text Regions Detected: {text_regions_found}")
                        create_download_button(result_image, "text_highlighted", "PNG")
                    else:
                        st.info("No clear text regions detected. Try with an image containing more distinct text.")

                except Exception as e:
                    st.error(f"Error detecting text: {str(e)}")


def multilang_ocr_tool():
    """Multi-language OCR"""
    st.subheader("🌍 Multi-language OCR")
    st.write("Extract text in multiple languages using AI")

    uploaded_file = st.file_uploader("Choose an image with text", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Multi-language OCR", use_container_width=True)

            language_hint = st.selectbox("Language Hint (optional):",
                                         ["Auto-detect", "English", "Spanish", "French", "German", "Chinese",
                                          "Japanese", "Arabic"])

            if st.button("Extract Text (Multi-language)"):
                with st.spinner("Extracting text..."):
                    # Convert image to bytes
                    img_bytes = io.BytesIO()
                    image.save(img_bytes, format='JPEG')
                    img_bytes.seek(0)

                    # Use Gemini AI for multilingual text extraction
                    if language_hint != "Auto-detect":
                        prompt = f"Extract all text from this image. The text is primarily in {language_hint}. Maintain original formatting and structure."
                    else:
                        prompt = "Extract all text from this image regardless of language. Maintain original formatting and structure."

                    extracted_text = extract_image_text(img_bytes.getvalue())

                    st.subheader("📄 Extracted Text")
                    if extracted_text:
                        st.text_area("Extracted Text:", extracted_text, height=200)
                        st.download_button(
                            label="Download Text File",
                            data=extracted_text,
                            file_name="multilang_text.txt",
                            mime="text/plain"
                        )


def business_card_scanner():
    """Business card scanner"""
    st.subheader("💼 Business Card Scanner")
    st.write("Extract information from business cards")

    uploaded_file = st.file_uploader("Choose a business card image", type=['png', 'jpg', 'jpeg', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Business Card", use_container_width=True)

            if st.button("Scan Business Card"):
                with st.spinner("Scanning business card..."):
                    # Convert image to bytes
                    img_bytes = io.BytesIO()
                    image.save(img_bytes, format='JPEG')
                    img_bytes.seek(0)

                    # Use Gemini AI to extract business card information
                    from utils.gemini_utils import analyze_image_content

                    prompt = """Extract information from this business card and structure it as:

                    NAME: [Full name]
                    TITLE: [Job title]
                    COMPANY: [Company name]
                    PHONE: [Phone number]
                    EMAIL: [Email address]
                    ADDRESS: [Physical address]
                    WEBSITE: [Website URL]
                    OTHER: [Any other relevant information]

                    If any field is not visible or unclear, mark it as "Not found"."""

                    extracted_info = analyze_image_content(img_bytes.getvalue(), prompt)

                    st.subheader("💼 Business Card Information")
                    st.text_area("Extracted Information:", extracted_info, height=300)

                    if extracted_info:
                        st.download_button(
                            label="Download Business Card Info",
                            data=extracted_info,
                            file_name="business_card_info.txt",
                            mime="text/plain"
                        )
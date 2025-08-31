import streamlit as st
from PIL import Image
import io
from utils.image_utils import load_image_from_upload, create_download_button
from utils.gemini_utils import (
    analyze_image_content,
    extract_image_text,
    analyze_image_quality,
    generate_image_caption,
    detect_image_objects,
    analyze_image_mood_emotions,
    suggest_image_improvements
)


def show_ai_tools():
    """Display AI-powered image tools using Gemini API"""
    st.title("🤖 AI-Powered Image Tools")
    st.markdown("Advanced image analysis and processing using Google's Gemini AI")
    st.markdown("---")

    # Tool selection
    ai_tools = [
        "Image Analysis & Description",
        "Text Extraction (OCR)",
        "Image Quality Assessment",
        "Caption Generation",
        "Object Detection",
        "Mood & Emotion Analysis",
        "Improvement Suggestions"
    ]

    selected_tool = st.selectbox("Select an AI Tool:", ai_tools)

    if selected_tool == "Image Analysis & Description":
        image_analysis_tool()
    elif selected_tool == "Text Extraction (OCR)":
        text_extraction_tool()
    elif selected_tool == "Image Quality Assessment":
        quality_assessment_tool()
    elif selected_tool == "Caption Generation":
        caption_generation_tool()
    elif selected_tool == "Object Detection":
        object_detection_tool()
    elif selected_tool == "Mood & Emotion Analysis":
        mood_analysis_tool()
    elif selected_tool == "Improvement Suggestions":
        improvement_suggestions_tool()


def image_analysis_tool():
    """AI-powered image analysis and description"""
    st.subheader("🔍 AI Image Analysis & Description")
    st.write("Upload an image to get a detailed AI-powered analysis of its content, composition, and visual elements.")

    uploaded_file = st.file_uploader("Choose an image file",
                                     type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
                                     key="analysis_upload")

    if uploaded_file is not None:
        try:
            image = load_image_from_upload(uploaded_file)
            if image is None:
                st.error("Failed to load the uploaded image. Please try a different image.")
                return
            st.image(image, caption="Image for Analysis", use_column_width=True)

            # Custom prompt option
            use_custom_prompt = st.checkbox("Use custom analysis prompt")
            custom_prompt = ""

            if use_custom_prompt:
                custom_prompt = st.text_area(
                    "Enter your custom analysis prompt:",
                    placeholder="e.g., Focus on the architectural details and historical significance of this building..."
                )

            if st.button("Analyze Image with AI", type="primary"):
                with st.spinner("Analyzing image with Gemini AI..."):
                    # Convert image to bytes
                    img_bytes = io.BytesIO()
                    image.save(img_bytes, format='JPEG')
                    img_bytes.seek(0)

                    # Get AI analysis
                    analysis = analyze_image_content(img_bytes.getvalue(), custom_prompt if custom_prompt else None)

                    st.subheader("🤖 AI Analysis Results")
                    st.write(analysis)

        except Exception as e:
            st.error(f"Error analyzing image: {str(e)}")


def text_extraction_tool():
    """AI-powered OCR and text extraction"""
    st.subheader("📝 AI Text Extraction (OCR)")
    st.write("Upload an image containing text to extract and transcribe all visible text using AI.")

    uploaded_file = st.file_uploader("Choose an image with text",
                                     type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
                                     key="ocr_upload")

    if uploaded_file is not None:
        try:
            image = load_image_from_upload(uploaded_file)
            if image is None:
                st.error("Failed to load the uploaded image. Please try a different image.")
                return
            st.image(image, caption="Image for Text Extraction", use_column_width=True)

            if st.button("Extract Text with AI", type="primary"):
                with st.spinner("Extracting text with Gemini AI..."):
                    # Convert image to bytes
                    img_bytes = io.BytesIO()
                    image.save(img_bytes, format='JPEG')
                    img_bytes.seek(0)

                    # Extract text
                    extracted_text = extract_image_text(img_bytes.getvalue())

                    st.subheader("📄 Extracted Text")
                    if "No text detected" in extracted_text or "Error" in extracted_text:
                        st.info(extracted_text)
                    else:
                        st.text_area("Extracted Text:", extracted_text, height=200)

                        # Option to download extracted text
                        if extracted_text and not extracted_text.startswith("Error"):
                            st.download_button(
                                label="Download Extracted Text",
                                data=extracted_text,
                                file_name="extracted_text.txt",
                                mime="text/plain"
                            )

        except Exception as e:
            st.error(f"Error extracting text: {str(e)}")


def quality_assessment_tool():
    """AI-powered image quality assessment"""
    st.subheader("⭐ AI Image Quality Assessment")
    st.write("Upload an image to get a comprehensive AI assessment of its quality and technical aspects.")

    uploaded_file = st.file_uploader("Choose an image for quality assessment",
                                     type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
                                     key="quality_upload")

    if uploaded_file is not None:
        try:
            image = load_image_from_upload(uploaded_file)
            if image is None:
                st.error("Failed to load the uploaded image. Please try a different image.")
                return
            st.image(image, caption="Image for Quality Assessment", use_column_width=True)

            if st.button("Assess Image Quality", type="primary"):
                with st.spinner("Analyzing image quality with Gemini AI..."):
                    # Convert image to bytes
                    img_bytes = io.BytesIO()
                    image.save(img_bytes, format='JPEG')
                    img_bytes.seek(0)

                    # Analyze quality
                    quality_analysis = analyze_image_quality(img_bytes.getvalue())

                    st.subheader("📊 Quality Assessment Results")
                    if quality_analysis["status"] == "success":
                        st.write(quality_analysis["analysis"])
                    else:
                        st.error(quality_analysis["analysis"])

        except Exception as e:
            st.error(f"Error assessing image quality: {str(e)}")


def caption_generation_tool():
    """AI-powered caption generation"""
    st.subheader("💭 AI Caption Generation")
    st.write("Upload an image to generate different styles of captions using AI.")

    uploaded_file = st.file_uploader("Choose an image for caption generation",
                                     type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
                                     key="caption_upload")

    if uploaded_file is not None:
        try:
            image = load_image_from_upload(uploaded_file)
            if image is None:
                st.error("Failed to load the uploaded image. Please try a different image.")
                return
            st.image(image, caption="Image for Caption Generation", use_column_width=True)

            # Caption style selection
            caption_style = st.selectbox(
                "Select caption style:",
                ["descriptive", "creative", "technical", "social"],
                format_func=lambda x: {
                    "descriptive": "Descriptive (Alt-text friendly)",
                    "creative": "Creative (Storytelling)",
                    "technical": "Technical (Photography focused)",
                    "social": "Social Media (Engaging)"
                }[x]
            )

            if st.button("Generate Caption", type="primary"):
                with st.spinner("Generating caption with Gemini AI..."):
                    # Convert image to bytes
                    img_bytes = io.BytesIO()
                    image.save(img_bytes, format='JPEG')
                    img_bytes.seek(0)

                    # Generate caption
                    caption = generate_image_caption(img_bytes.getvalue(), caption_style)

                    st.subheader(f"📝 Generated Caption ({caption_style.title()} Style)")
                    st.write(caption)

                    # Option to copy caption
                    if caption and not caption.startswith("Error"):
                        st.code(caption, language=None)

        except Exception as e:
            st.error(f"Error generating caption: {str(e)}")


def object_detection_tool():
    """AI-powered object detection and identification"""
    st.subheader("🎯 AI Object Detection")
    st.write("Upload an image to identify and describe all objects, people, and items visible in the image.")

    uploaded_file = st.file_uploader("Choose an image for object detection",
                                     type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
                                     key="objects_upload")

    if uploaded_file is not None:
        try:
            image = load_image_from_upload(uploaded_file)
            if image is None:
                st.error("Failed to load the uploaded image. Please try a different image.")
                return
            st.image(image, caption="Image for Object Detection", use_column_width=True)

            if st.button("Detect Objects", type="primary"):
                with st.spinner("Detecting objects with Gemini AI..."):
                    # Convert image to bytes
                    img_bytes = io.BytesIO()
                    image.save(img_bytes, format='JPEG')
                    img_bytes.seek(0)

                    # Detect objects
                    objects = detect_image_objects(img_bytes.getvalue())

                    st.subheader("🔍 Detected Objects")
                    st.write(objects)

        except Exception as e:
            st.error(f"Error detecting objects: {str(e)}")


def mood_analysis_tool():
    """AI-powered mood and emotion analysis"""
    st.subheader("😊 AI Mood & Emotion Analysis")
    st.write("Upload an image to analyze the mood, emotions, and atmosphere conveyed by the visual content.")

    uploaded_file = st.file_uploader("Choose an image for mood analysis",
                                     type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
                                     key="mood_upload")

    if uploaded_file is not None:
        try:
            image = load_image_from_upload(uploaded_file)
            if image is None:
                st.error("Failed to load the uploaded image. Please try a different image.")
                return
            st.image(image, caption="Image for Mood Analysis", use_column_width=True)

            if st.button("Analyze Mood & Emotions", type="primary"):
                with st.spinner("Analyzing mood with Gemini AI..."):
                    # Convert image to bytes
                    img_bytes = io.BytesIO()
                    image.save(img_bytes, format='JPEG')
                    img_bytes.seek(0)

                    # Analyze mood
                    mood_analysis = analyze_image_mood_emotions(img_bytes.getvalue())

                    st.subheader("🎭 Mood & Emotion Analysis")
                    st.write(mood_analysis)

        except Exception as e:
            st.error(f"Error analyzing mood: {str(e)}")


def improvement_suggestions_tool():
    """AI-powered image improvement suggestions"""
    st.subheader("✨ AI Improvement Suggestions")
    st.write(
        "Upload an image to get professional suggestions on how to improve its composition, quality, and visual impact.")

    uploaded_file = st.file_uploader("Choose an image for improvement suggestions",
                                     type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
                                     key="improvements_upload")

    if uploaded_file is not None:
        try:
            image = load_image_from_upload(uploaded_file)
            if image is None:
                st.error("Failed to load the uploaded image. Please try a different image.")
                return
            st.image(image, caption="Image for Improvement Analysis", use_column_width=True)

            if st.button("Get Improvement Suggestions", type="primary"):
                with st.spinner("Generating suggestions with Gemini AI..."):
                    # Convert image to bytes
                    img_bytes = io.BytesIO()
                    image.save(img_bytes, format='JPEG')
                    img_bytes.seek(0)

                    # Get improvement suggestions
                    suggestions = suggest_image_improvements(img_bytes.getvalue())

                    st.subheader("💡 Professional Improvement Suggestions")
                    st.write(suggestions)

        except Exception as e:
            st.error(f"Error generating suggestions: {str(e)}")
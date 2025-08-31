import json
import logging
import os
import tempfile
from typing import Optional, List, Dict, Any

from google import genai
from google.genai import types
from pydantic import BaseModel
import streamlit as st


# Initialize the Gemini client
def get_gemini_client():
    """Initialize and return the Gemini client"""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set")
    return genai.Client(api_key=api_key)


def analyze_image_content(image_bytes: bytes, custom_prompt: Optional[str] = None) -> str:
    """
    Analyze an image and describe its content using Gemini vision model

    Args:
        image_bytes: Image data as bytes
        custom_prompt: Optional custom prompt for analysis

    Returns:
        String description of the image content
    """
    try:
        client = get_gemini_client()

        default_prompt = ("Analyze this image in detail and describe its key elements, "
                          "objects, colors, composition, and any notable aspects. "
                          "Provide a comprehensive but concise description.")

        prompt = custom_prompt if custom_prompt else default_prompt

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg",
                ),
                prompt
            ],
        )

        return response.text if response.text else "Unable to analyze image content"

    except Exception as e:
        return f"Error analyzing image: {str(e)}"


def extract_image_text(image_bytes: bytes) -> str:
    """
    Extract and read text from an image using Gemini OCR capabilities

    Args:
        image_bytes: Image data as bytes

    Returns:
        Extracted text from the image
    """
    try:
        client = get_gemini_client()

        prompt = ("Please extract and transcribe all visible text from this image. "
                  "Maintain the original formatting and structure as much as possible. "
                  "If no text is found, please indicate that.")

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg",
                ),
                prompt
            ],
        )

        return response.text if response.text else "No text detected in image"

    except Exception as e:
        return f"Error extracting text from image: {str(e)}"


def analyze_image_quality(image_bytes: bytes) -> Dict[str, Any]:
    """
    Analyze image quality and provide improvement suggestions

    Args:
        image_bytes: Image data as bytes

    Returns:
        Dictionary containing quality analysis and suggestions
    """
    try:
        client = get_gemini_client()

        prompt = """Analyze this image's quality and provide a detailed assessment including:
        1. Overall quality score (1-10)
        2. Brightness and contrast levels
        3. Sharpness and focus quality
        4. Color balance and saturation
        5. Any visible noise or artifacts
        6. Specific suggestions for improvement

        Please format your response as structured text with clear sections."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg",
                ),
                prompt
            ],
        )

        # Parse the response into a structured format
        analysis_text = response.text if response.text else "Unable to analyze image quality"

        return {
            "analysis": analysis_text,
            "status": "success"
        }

    except Exception as e:
        return {
            "analysis": f"Error analyzing image quality: {str(e)}",
            "status": "error"
        }


def generate_image_caption(image_bytes: bytes, style: str = "descriptive") -> str:
    """
    Generate captions for images in different styles

    Args:
        image_bytes: Image data as bytes
        style: Caption style - "descriptive", "creative", "technical", or "social"

    Returns:
        Generated caption text
    """
    try:
        client = get_gemini_client()

        style_prompts = {
            "descriptive": "Create a clear, factual description of this image suitable for alt-text or accessibility.",
            "creative": "Write a creative, engaging caption for this image suitable for social media or storytelling.",
            "technical": "Provide a technical analysis of this image including composition, lighting, and photographic elements.",
            "social": "Create a catchy, engaging social media caption for this image with relevant hashtag suggestions."
        }

        prompt = style_prompts.get(style, style_prompts["descriptive"])

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg",
                ),
                prompt
            ],
        )

        return response.text if response.text else "Unable to generate caption"

    except Exception as e:
        return f"Error generating caption: {str(e)}"


def detect_image_objects(image_bytes: bytes) -> str:
    """
    Detect and identify objects in the image

    Args:
        image_bytes: Image data as bytes

    Returns:
        List of detected objects and their descriptions
    """
    try:
        client = get_gemini_client()

        prompt = """Identify and list all objects, people, animals, and items visible in this image. 
        For each item, provide:
        1. Object name/type
        2. Brief description
        3. Approximate location in the image (if relevant)
        4. Any notable characteristics

        Format as a structured list."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg",
                ),
                prompt
            ],
        )

        return response.text if response.text else "Unable to detect objects"

    except Exception as e:
        return f"Error detecting objects: {str(e)}"


def analyze_image_mood_emotions(image_bytes: bytes) -> str:
    """
    Analyze the mood, emotions, and atmosphere conveyed by the image

    Args:
        image_bytes: Image data as bytes

    Returns:
        Analysis of mood and emotional content
    """
    try:
        client = get_gemini_client()

        prompt = """Analyze the mood, emotions, and atmosphere conveyed by this image. Consider:
        1. Overall emotional tone
        2. Facial expressions (if people are present)
        3. Color psychology and lighting effects
        4. Composition and visual elements that contribute to mood
        5. Any symbolic or emotional significance

        Provide a detailed but concise analysis."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg",
                ),
                prompt
            ],
        )

        return response.text if response.text else "Unable to analyze mood and emotions"

    except Exception as e:
        return f"Error analyzing mood and emotions: {str(e)}"


def suggest_image_improvements(image_bytes: bytes) -> str:
    """
    Suggest specific improvements that could be made to the image

    Args:
        image_bytes: Image data as bytes

    Returns:
        Detailed suggestions for image improvement
    """
    try:
        client = get_gemini_client()

        prompt = """As a professional photo editor and photographer, analyze this image and provide specific, actionable suggestions for improvement. Consider:
        1. Composition and framing adjustments
        2. Lighting and exposure corrections
        3. Color balance and saturation tweaks
        4. Cropping or aspect ratio changes
        5. Background or foreground enhancements
        6. Any technical issues that could be fixed

        Provide practical, implementable suggestions."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg",
                ),
                prompt
            ],
        )

        return response.text if response.text else "Unable to provide improvement suggestions"

    except Exception as e:
        return f"Error generating improvement suggestions: {str(e)}"
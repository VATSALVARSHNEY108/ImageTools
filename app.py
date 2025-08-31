import streamlit as st
import os
from tools.conversion_tools import show_conversion_tools
from tools.editing_tools import show_editing_tools
from tools.design_tools import show_design_tools
from tools.color_tools import show_color_tools
from tools.analysis_tools import show_analysis_tools
from tools.compression_tools import show_compression_tools
from tools.automation_tools import show_automation_tools
from tools.annotation_tools import show_annotation_tools
from tools.text_tools import show_text_tools
from tools.ai_tools import show_ai_tools
from tools.effects_tools import show_effects_tools
from tools.hosting_tools import show_hosting_tools
from tools.misc_tools import show_misc_tools

# Configure page
st.set_page_config(
    page_title="Image Processing Toolkit",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'dashboard'


def show_dashboard():
    """Display the main dashboard with category boxes"""
    st.title("🖼️ Comprehensive Image Processing Toolkit")
    st.markdown("---")

    # Category definitions
    categories = [
        {
            "name": "🔄 Image Conversion Tools",
            "description": "Format conversion, batch processing, vector to raster",
            "page": "conversion",
            "icon": "🔄"
        },
        {
            "name": "✂️ Image Editing & Retouching Tools",
            "description": "Crop, resize, color correction, noise reduction",
            "page": "editing",
            "icon": "✂️"
        },
        {
            "name": "🎨 Image Design & Drawing Tools",
            "description": "Canvas creation, drawing tools, text overlay",
            "page": "design",
            "icon": "🎨"
        },
        {
            "name": "🌈 Color Tools",
            "description": "Palette extraction, gradients, color analysis",
            "page": "color",
            "icon": "🌈"
        },
        {
            "name": "🔍 Image Analysis Tools",
            "description": "Metadata, similarity, face detection, quality assessment",
            "page": "analysis",
            "icon": "🔍"
        },
        {
            "name": "💾 Image Compression & Optimization",
            "description": "Size reduction, quality optimization, batch compression",
            "page": "compression",
            "icon": "💾"
        },
        {
            "name": "⚡ Image Automation & Batch Tools",
            "description": "Batch processing, bulk operations, workflow automation",
            "page": "automation",
            "icon": "⚡"
        },
        {
            "name": "📝 Image Annotation & Markup",
            "description": "Shapes, arrows, text annotations, highlighting",
            "page": "annotation",
            "icon": "📝"
        },
        {
            "name": "📄 Image Text Tools",
            "description": "OCR extraction, text-to-image, font analysis",
            "page": "text",
            "icon": "📄"
        },
        {
            "name": "🤖 AI-Powered Image Tools",
            "description": "Enhancement, background removal, style transfer",
            "page": "ai",
            "icon": "🤖"
        },
        {
            "name": "✨ Image Effects & Fun Tools",
            "description": "Filters, artistic effects, vintage styles",
            "page": "effects",
            "icon": "✨"
        },
        {
            "name": "☁️ Image Hosting & Sharing Tools",
            "description": "Gallery creation, sharing links, embed codes",
            "page": "hosting",
            "icon": "☁️"
        },
        {
            "name": "🛠️ Miscellaneous Tools",
            "description": "Image comparison, pixel art, puzzles, EXIF manipulation",
            "page": "misc",
            "icon": "🛠️"
        }
    ]

    # Create grid layout - 3 columns per row
    cols_per_row = 3
    rows = (len(categories) + cols_per_row - 1) // cols_per_row

    for row in range(rows):
        cols = st.columns(cols_per_row)

        for col_idx in range(cols_per_row):
            category_idx = row * cols_per_row + col_idx

            if category_idx < len(categories):
                category = categories[category_idx]

                with cols[col_idx]:
                    # Create clickable container
                    with st.container():
                        st.markdown(f"""
                        <div style="
                            border: 2px solid #ddd;
                            border-radius: 10px;
                            padding: 20px;
                            margin: 10px 0;
                            text-align: center;
                            background-color: #f8f9fa;
                            cursor: pointer;
                            transition: all 0.3s ease;
                        ">
                            <div style="font-size: 2em; margin-bottom: 10px;">{category['icon']}</div>
                            <h3 style="color: #333; margin: 10px 0;">{category['name']}</h3>
                            <p style="color: #666; font-size: 0.9em;">{category['description']}</p>
                        </div>
                        """, unsafe_allow_html=True)

                        if st.button(f"Open {category['name']}", key=f"btn_{category['page']}",
                                     use_container_width=True):
                            st.session_state.current_page = category['page']
                            st.rerun()


def show_back_button():
    """Show back button to return to dashboard"""
    if st.button("← Back to Dashboard", key="back_btn"):
        st.session_state.current_page = 'dashboard'
        st.rerun()


# Main routing logic
def main():
    current_page = st.session_state.current_page

    if current_page == 'dashboard':
        show_dashboard()
    elif current_page == 'conversion':
        show_back_button()
        show_conversion_tools()
    elif current_page == 'editing':
        show_back_button()
        show_editing_tools()
    elif current_page == 'design':
        show_back_button()
        show_design_tools()
    elif current_page == 'color':
        show_back_button()
        show_color_tools()
    elif current_page == 'analysis':
        show_back_button()
        show_analysis_tools()
    elif current_page == 'compression':
        show_back_button()
        show_compression_tools()
    elif current_page == 'automation':
        show_back_button()
        show_automation_tools()
    elif current_page == 'annotation':
        show_back_button()
        show_annotation_tools()
    elif current_page == 'text':
        show_back_button()
        show_text_tools()
    elif current_page == 'ai':
        show_back_button()
        show_ai_tools()
    elif current_page == 'effects':
        show_back_button()
        show_effects_tools()
    elif current_page == 'hosting':
        show_back_button()
        show_hosting_tools()
    elif current_page == 'misc':
        show_back_button()
        show_misc_tools()


if __name__ == "__main__":
    main()

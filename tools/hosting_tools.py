import streamlit as st
from PIL import Image
import io
import base64
import json
import zipfile
from utils.image_utils import load_image_from_upload, create_download_button, pil_to_bytes


def show_hosting_tools():
    """Display image hosting and sharing tools"""
    st.title("☁️ Image Hosting & Sharing Tools")
    st.markdown("Create galleries, generate sharing links, and manage image collections")
    st.markdown("---")

    # Tool selection
    hosting_tools = [
        "Gallery Creator",
        "Image Collection Manager",
        "Embed Code Generator",
        "Sharing Link Creator",
        "Image Metadata Manager",
        "Portfolio Generator",
        "Slideshow Creator"
    ]

    selected_tool = st.selectbox("Select Hosting Tool:", hosting_tools)

    if selected_tool == "Gallery Creator":
        gallery_creator()
    elif selected_tool == "Image Collection Manager":
        collection_manager()
    elif selected_tool == "Embed Code Generator":
        embed_code_generator()
    elif selected_tool == "Sharing Link Creator":
        sharing_link_creator()
    elif selected_tool == "Image Metadata Manager":
        metadata_manager()
    elif selected_tool == "Portfolio Generator":
        portfolio_generator()
    elif selected_tool == "Slideshow Creator":
        slideshow_creator()


def gallery_creator():
    """Create image galleries"""
    st.subheader("🖼️ Gallery Creator")
    st.write("Create beautiful image galleries from multiple images")

    uploaded_files = st.file_uploader(
        "Choose images for gallery",
        type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Selected {len(uploaded_files)} images")

        # Gallery settings
        col1, col2 = st.columns(2)

        with col1:
            gallery_title = st.text_input("Gallery Title:", "My Image Gallery")
            columns = st.selectbox("Gallery Columns:", [2, 3, 4, 5], index=1)

        with col2:
            show_captions = st.checkbox("Show Image Names", value=True)
            gallery_style = st.selectbox("Gallery Style:", ["Grid", "Masonry", "Carousel"])

        if st.button("Create Gallery"):
            try:
                # Load all images
                images = []
                for uploaded_file in uploaded_files:
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        images.append({
                            'image': image,
                            'name': uploaded_file.name,
                            'size': image.size
                        })

                if images:
                    # Display gallery
                    st.subheader(f"📸 {gallery_title}")

                    if gallery_style == "Grid":
                        display_grid_gallery(images, columns, show_captions)
                    elif gallery_style == "Masonry":
                        display_masonry_gallery(images, columns, show_captions)
                    elif gallery_style == "Carousel":
                        display_carousel_gallery(images, show_captions)

                    # Generate HTML gallery
                    html_gallery = generate_html_gallery(images, gallery_title, columns, show_captions, gallery_style)

                    st.subheader("💾 Download Gallery")
                    st.download_button(
                        label="Download HTML Gallery",
                        data=html_gallery,
                        file_name=f"{gallery_title.lower().replace(' ', '_')}_gallery.html",
                        mime="text/html"
                    )

            except Exception as e:
                st.error(f"Error creating gallery: {str(e)}")


def collection_manager():
    """Manage image collections"""
    st.subheader("📁 Image Collection Manager")
    st.write("Organize and manage your image collections")

    uploaded_files = st.file_uploader(
        "Choose images to organize",
        type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Managing {len(uploaded_files)} images")

        # Collection settings
        collection_name = st.text_input("Collection Name:", "My Collection")

        # Display images with info
        for i, uploaded_file in enumerate(uploaded_files):
            image = load_image_from_upload(uploaded_file)
            if image:
                col1, col2, col3 = st.columns([1, 2, 1])

                with col1:
                    st.image(image, use_container_width=True)

                with col2:
                    st.write(f"**{uploaded_file.name}**")
                    st.write(f"Size: {image.size[0]} x {image.size[1]} pixels")
                    st.write(f"Mode: {image.mode}")
                    st.write(f"File size: {len(uploaded_file.getvalue())} bytes")

                with col3:
                    if st.button(f"Remove", key=f"remove_{i}"):
                        st.info("Image marked for removal")

        if st.button("Create Collection Package"):
            try:
                # Create ZIP with all images and metadata
                zip_buffer = io.BytesIO()
                metadata = {
                    "collection_name": collection_name,
                    "total_images": len(uploaded_files),
                    "images": []
                }

                with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                    for uploaded_file in uploaded_files:
                        # Add image to zip
                        zip_file.writestr(uploaded_file.name, uploaded_file.getvalue())

                        # Add metadata
                        image = load_image_from_upload(uploaded_file)
                        if image:
                            metadata["images"].append({
                                "filename": uploaded_file.name,
                                "size": image.size,
                                "mode": image.mode,
                                "file_size": len(uploaded_file.getvalue())
                            })

                    # Add metadata file
                    zip_file.writestr("collection_metadata.json", json.dumps(metadata, indent=2))

                st.download_button(
                    label="Download Collection Package",
                    data=zip_buffer.getvalue(),
                    file_name=f"{collection_name.lower().replace(' ', '_')}_collection.zip",
                    mime="application/zip"
                )

            except Exception as e:
                st.error(f"Error creating collection: {str(e)}")


def embed_code_generator():
    """Generate embed codes for images"""
    st.subheader("</> Embed Code Generator")
    st.write("Generate HTML embed codes for your images")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Embed Code", use_container_width=True)

            # Embed settings
            col1, col2 = st.columns(2)

            with col1:
                embed_width = st.number_input("Embed Width (px):", min_value=100, max_value=1200, value=400)
                embed_height = st.number_input("Embed Height (px):", min_value=100, max_value=800, value=300)

            with col2:
                alt_text = st.text_input("Alt Text:", uploaded_file.name)
                link_url = st.text_input("Link URL (optional):")

            if st.button("Generate Embed Code"):
                try:
                    # Convert image to base64
                    img_bytes = pil_to_bytes(image, 'PNG')
                    img_base64 = base64.b64encode(img_bytes).decode()

                    # Generate embed codes
                    html_embed = f'''<img src="data:image/png;base64,{img_base64}" 
                                     width="{embed_width}" height="{embed_height}" 
                                     alt="{alt_text}" />'''

                    if link_url:
                        html_embed = f'<a href="{link_url}">{html_embed}</a>'

                    markdown_embed = f'![{alt_text}](data:image/png;base64,{img_base64})'

                    # Display embed codes
                    st.subheader("📋 Embed Codes")

                    st.write("**HTML Embed Code:**")
                    st.code(html_embed, language="html")

                    st.write("**Markdown Embed Code:**")
                    st.code(markdown_embed, language="markdown")

                    # Preview
                    st.subheader("👀 Preview")
                    st.markdown(html_embed, unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"Error generating embed code: {str(e)}")


def sharing_link_creator():
    """Create sharing links for images"""
    st.subheader("🔗 Sharing Link Creator")
    st.write("Create shareable links and QR codes for your images")

    uploaded_file = st.file_uploader("Choose an image to share", type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image to Share", use_container_width=True)

            # Sharing settings
            share_title = st.text_input("Share Title:", uploaded_file.name)
            share_description = st.text_area("Share Description:", height=100)

            if st.button("Generate Sharing Content"):
                try:
                    # Convert image to base64 for data URL
                    img_bytes = pil_to_bytes(image, 'JPEG')
                    img_base64 = base64.b64encode(img_bytes).decode()
                    data_url = f"data:image/jpeg;base64,{img_base64}"

                    st.subheader("📤 Sharing Options")

                    # Data URL for direct sharing
                    st.write("**Direct Image Link (Data URL):**")
                    st.text_area("Copy this link:", data_url, height=100)

                    # Social media sharing text
                    social_text = f"Check out this image: {share_title}"
                    if share_description:
                        social_text += f"\n\n{share_description}"

                    st.write("**Social Media Text:**")
                    st.text_area("Social media caption:", social_text, height=100)

                    # Email template
                    email_subject = f"Sharing: {share_title}"
                    email_body = f"""Hi,

I wanted to share this image with you: {share_title}

{share_description}

Best regards"""

                    st.write("**Email Template:**")
                    st.text_area("Email body:", email_body, height=150)

                    st.info(
                        "💡 Note: For production use, consider uploading images to a cloud storage service and sharing those URLs instead of data URLs for better performance.")

                except Exception as e:
                    st.error(f"Error generating sharing content: {str(e)}")


def metadata_manager():
    """Manage image metadata"""
    st.subheader("📊 Image Metadata Manager")
    st.write("View and manage image metadata and EXIF data")

    uploaded_file = st.file_uploader("Choose an image", type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Metadata Analysis", use_container_width=True)

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("📋 Basic Information")
                st.write(f"**Filename:** {uploaded_file.name}")
                st.write(f"**Dimensions:** {image.size[0]} × {image.size[1]} pixels")
                st.write(f"**Mode:** {image.mode}")
                st.write(f"**Format:** {image.format}")
                st.write(f"**File Size:** {len(uploaded_file.getvalue())} bytes")

            with col2:
                st.subheader("🏷️ EXIF Data")
                try:
                    exif_data = image.getexif()
                    if exif_data:
                        for tag_id, value in exif_data.items():
                            tag = Image.ExifTags.TAGS.get(tag_id, tag_id)
                            st.write(f"**{tag}:** {value}")
                    else:
                        st.info("No EXIF data found")

                except Exception as e:
                    st.info("Could not read EXIF data")

            # Custom metadata
            st.subheader("✏️ Add Custom Metadata")
            custom_title = st.text_input("Title:")
            custom_description = st.text_area("Description:")
            custom_tags = st.text_input("Tags (comma-separated):")
            custom_author = st.text_input("Author:")

            if st.button("Generate Metadata File"):
                metadata = {
                    "filename": uploaded_file.name,
                    "dimensions": f"{image.size[0]}x{image.size[1]}",
                    "mode": image.mode,
                    "format": image.format,
                    "file_size": len(uploaded_file.getvalue()),
                    "custom_metadata": {
                        "title": custom_title,
                        "description": custom_description,
                        "tags": [tag.strip() for tag in custom_tags.split(",") if tag.strip()],
                        "author": custom_author
                    }
                }

                metadata_json = json.dumps(metadata, indent=2)

                st.download_button(
                    label="Download Metadata File",
                    data=metadata_json,
                    file_name=f"{uploaded_file.name}_metadata.json",
                    mime="application/json"
                )


def portfolio_generator():
    """Generate image portfolios"""
    st.subheader("💼 Portfolio Generator")
    st.write("Create professional image portfolios")

    uploaded_files = st.file_uploader(
        "Choose portfolio images",
        type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Portfolio with {len(uploaded_files)} images")

        # Portfolio settings
        portfolio_title = st.text_input("Portfolio Title:", "My Photography Portfolio")
        portfolio_subtitle = st.text_input("Subtitle:", "A collection of my best work")
        author_name = st.text_input("Your Name:", "Photographer")

        if st.button("Generate Portfolio"):
            try:
                # Create portfolio HTML
                portfolio_html = generate_portfolio_html(uploaded_files, portfolio_title, portfolio_subtitle,
                                                         author_name)

                # Preview
                st.subheader("🔍 Portfolio Preview")
                st.info("Preview shows simplified version. Download for full interactive portfolio.")

                # Display images in grid
                cols = st.columns(3)
                for i, uploaded_file in enumerate(uploaded_files[:9]):  # Show max 9 for preview
                    image = load_image_from_upload(uploaded_file)
                    if image:
                        with cols[i % 3]:
                            st.image(image, caption=uploaded_file.name, use_container_width=True)

                st.download_button(
                    label="Download Portfolio HTML",
                    data=portfolio_html,
                    file_name=f"{portfolio_title.lower().replace(' ', '_')}_portfolio.html",
                    mime="text/html"
                )

            except Exception as e:
                st.error(f"Error generating portfolio: {str(e)}")


def slideshow_creator():
    """Create image slideshows"""
    st.subheader("🎬 Slideshow Creator")
    st.write("Create interactive image slideshows")

    uploaded_files = st.file_uploader(
        "Choose slideshow images",
        type=['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.write(f"Slideshow with {len(uploaded_files)} images")

        # Slideshow settings
        slideshow_title = st.text_input("Slideshow Title:", "My Slideshow")
        transition_duration = st.slider("Transition Duration (seconds):", 1, 10, 3)
        auto_advance = st.checkbox("Auto-advance slides", value=True)

        if st.button("Create Slideshow"):
            try:
                # Basic slideshow preview
                st.subheader("🎥 Slideshow Preview")

                if 'slide_index' not in st.session_state:
                    st.session_state.slide_index = 0

                col1, col2, col3 = st.columns([1, 3, 1])

                with col1:
                    if st.button("⬅️ Previous") and st.session_state.slide_index > 0:
                        st.session_state.slide_index -= 1
                        st.rerun()

                with col3:
                    if st.button("Next ➡️") and st.session_state.slide_index < len(uploaded_files) - 1:
                        st.session_state.slide_index += 1
                        st.rerun()

                with col2:
                    current_file = uploaded_files[st.session_state.slide_index]
                    image = load_image_from_upload(current_file)
                    if image:
                        st.image(image,
                                 caption=f"{current_file.name} ({st.session_state.slide_index + 1}/{len(uploaded_files)})",
                                 use_container_width=True)

                # Generate slideshow HTML
                slideshow_html = generate_slideshow_html(uploaded_files, slideshow_title, transition_duration,
                                                         auto_advance)

                st.download_button(
                    label="Download Interactive Slideshow",
                    data=slideshow_html,
                    file_name=f"{slideshow_title.lower().replace(' ', '_')}_slideshow.html",
                    mime="text/html"
                )

            except Exception as e:
                st.error(f"Error creating slideshow: {str(e)}")


# Helper functions
def display_grid_gallery(images, columns, show_captions):
    """Display images in a grid layout"""
    cols = st.columns(columns)
    for i, img_data in enumerate(images):
        with cols[i % columns]:
            caption = img_data['name'] if show_captions else None
            st.image(img_data['image'], caption=caption, use_container_width=True)


def display_masonry_gallery(images, columns, show_captions):
    """Display images in a masonry layout (simplified as grid)"""
    display_grid_gallery(images, columns, show_captions)


def display_carousel_gallery(images, show_captions):
    """Display images in a carousel (simplified as single column)"""
    for img_data in images:
        caption = img_data['name'] if show_captions else None
        st.image(img_data['image'], caption=caption, use_container_width=True)


def generate_html_gallery(images, title, columns, show_captions, style):
    """Generate HTML gallery"""
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{title}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .gallery {{ display: grid; grid-template-columns: repeat({columns}, 1fr); gap: 10px; }}
            .gallery img {{ width: 100%; height: auto; }}
            .caption {{ text-align: center; margin: 5px 0; }}
        </style>
    </head>
    <body>
        <h1>{title}</h1>
        <div class="gallery">
    """

    for img_data in images:
        img_bytes = pil_to_bytes(img_data['image'], 'JPEG')
        img_base64 = base64.b64encode(img_bytes).decode()

        html += f'<div><img src="data:image/jpeg;base64,{img_base64}" alt="{img_data["name"]}">'
        if show_captions:
            html += f'<div class="caption">{img_data["name"]}</div>'
        html += '</div>'

    html += """
        </div>
    </body>
    </html>
    """

    return html


def generate_portfolio_html(uploaded_files, title, subtitle, author):
    """Generate portfolio HTML"""
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{title}</title>
        <style>
            body {{ font-family: 'Arial', sans-serif; margin: 0; padding: 0; background-color: #f5f5f5; }}
            .header {{ background-color: #333; color: white; text-align: center; padding: 50px 20px; }}
            .portfolio {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; padding: 20px; }}
            .portfolio img {{ width: 100%; height: auto; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
            .footer {{ background-color: #333; color: white; text-align: center; padding: 20px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
            <p>By {author}</p>
        </div>
        <div class="portfolio">
    """

    for uploaded_file in uploaded_files:
        image = load_image_from_upload(uploaded_file)
        if image:
            img_bytes = pil_to_bytes(image, 'JPEG')
            img_base64 = base64.b64encode(img_bytes).decode()
            html += f'<img src="data:image/jpeg;base64,{img_base64}" alt="{uploaded_file.name}">'

    html += f"""
        </div>
        <div class="footer">
            <p>&copy; 2024 {author}. All rights reserved.</p>
        </div>
    </body>
    </html>
    """

    return html


def generate_slideshow_html(uploaded_files, title, duration, auto_advance):
    """Generate slideshow HTML"""
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{title}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 0; padding: 0; background-color: #000; }}
            .slideshow-container {{ position: relative; max-width: 100%; margin: auto; }}
            .slide {{ display: none; text-align: center; }}
            .slide.active {{ display: block; }}
            .slide img {{ width: 100%; height: 90vh; object-fit: contain; }}
            .controls {{ text-align: center; padding: 20px; }}
            .controls button {{ background-color: #333; color: white; border: none; padding: 10px 20px; margin: 0 10px; cursor: pointer; }}
            .title {{ color: white; text-align: center; padding: 20px; }}
        </style>
    </head>
    <body>
        <div class="title">
            <h1>{title}</h1>
        </div>
        <div class="slideshow-container">
    """

    for i, uploaded_file in enumerate(uploaded_files):
        image = load_image_from_upload(uploaded_file)
        if image:
            img_bytes = pil_to_bytes(image, 'JPEG')
            img_base64 = base64.b64encode(img_bytes).decode()
            active_class = "active" if i == 0 else ""
            html += f'''<div class="slide {active_class}">
                <img src="data:image/jpeg;base64,{img_base64}" alt="{uploaded_file.name}">
            </div>'''

    auto_js = f"""
        setInterval(function() {{
            nextSlide();
        }}, {duration * 1000});
    """ if auto_advance else ""

    html += f"""
        </div>
        <div class="controls">
            <button onclick="prevSlide()">Previous</button>
            <button onclick="nextSlide()">Next</button>
        </div>
        <script>
            let currentSlide = 0;
            const slides = document.querySelectorAll('.slide');

            function showSlide(n) {{
                slides[currentSlide].classList.remove('active');
                currentSlide = (n + slides.length) % slides.length;
                slides[currentSlide].classList.add('active');
            }}

            function nextSlide() {{ showSlide(currentSlide + 1); }}
            function prevSlide() {{ showSlide(currentSlide - 1); }}

            {auto_js}
        </script>
    </body>
    </html>
    """

    return html
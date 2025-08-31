import streamlit as st
from PIL import Image, ExifTags
import numpy as np
import cv2
import os
import json
from utils.image_utils import load_image_from_upload, create_download_button, display_image_comparison
import hashlib
from datetime import datetime


def show_analysis_tools():
    st.title("🔍 Image Analysis Tools")
    st.markdown("Analyze and extract information from images.")

    # Tool selection
    tool_options = [
        "Metadata Extraction",
        "Image Similarity Comparison",
        "Duplicate Detection",
        "Quality Assessment",
        "Face Detection",
        "Object Recognition",
        "Barcode/QR Scanning",
        "Image Statistics",
        "Focus Analysis",
        "Noise Analysis"
    ]

    selected_tool = st.selectbox("Select Analysis Tool:", tool_options)
    st.markdown("---")

    if selected_tool == "Metadata Extraction":
        metadata_extraction()
    elif selected_tool == "Image Similarity Comparison":
        image_similarity_comparison()
    elif selected_tool == "Duplicate Detection":
        duplicate_detection()
    elif selected_tool == "Quality Assessment":
        quality_assessment()
    elif selected_tool == "Face Detection":
        face_detection()
    elif selected_tool == "Object Recognition":
        object_recognition()
    elif selected_tool == "Barcode/QR Scanning":
        barcode_qr_scanning()
    elif selected_tool == "Image Statistics":
        image_statistics()
    elif selected_tool == "Focus Analysis":
        focus_analysis()
    elif selected_tool == "Noise Analysis":
        noise_analysis()


def metadata_extraction():
    st.subheader("Metadata Extraction")
    st.write("Extract EXIF and other metadata from images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image", use_column_width=True)

            # Basic file information
            st.subheader("File Information")
            file_info = {
                "Filename": uploaded_file.name,
                "File Size": f"{len(uploaded_file.getvalue())} bytes",
                "Format": image.format,
                "Mode": image.mode,
                "Dimensions": f"{image.width} × {image.height} pixels",
                "Aspect Ratio": f"{image.width / image.height:.2f}:1"
            }

            for key, value in file_info.items():
                st.write(f"**{key}:** {value}")

            # EXIF data extraction
            st.subheader("EXIF Data")
            exif_data = extract_exif_data(image)

            if exif_data:
                # Display in expandable sections
                camera_info = {}
                settings_info = {}
                location_info = {}
                other_info = {}

                for tag, value in exif_data.items():
                    if tag in ['Make', 'Model', 'LensModel', 'LensMake']:
                        camera_info[tag] = value
                    elif tag in ['ExposureTime', 'FNumber', 'ISO', 'FocalLength', 'Flash', 'WhiteBalance']:
                        settings_info[tag] = value
                    elif tag in ['GPSLatitude', 'GPSLongitude', 'GPSAltitude']:
                        location_info[tag] = value
                    else:
                        other_info[tag] = value

                # Display categorized EXIF data
                if camera_info:
                    with st.expander("Camera Information"):
                        for key, value in camera_info.items():
                            st.write(f"**{key}:** {value}")

                if settings_info:
                    with st.expander("Camera Settings"):
                        for key, value in settings_info.items():
                            st.write(f"**{key}:** {value}")

                if location_info:
                    with st.expander("Location Information"):
                        for key, value in location_info.items():
                            st.write(f"**{key}:** {value}")

                if other_info:
                    with st.expander("Other Metadata"):
                        for key, value in other_info.items():
                            st.write(f"**{key}:** {value}")

                # Export metadata
                if st.button("Export Metadata as JSON"):
                    metadata_json = {
                        "file_info": file_info,
                        "exif_data": exif_data
                    }

                    json_str = json.dumps(metadata_json, indent=2, default=str)
                    st.download_button(
                        label="Download Metadata JSON",
                        data=json_str,
                        file_name=f"{os.path.splitext(uploaded_file.name)[0]}_metadata.json",
                        mime="application/json"
                    )
            else:
                st.info("No EXIF data found in this image.")


def extract_exif_data(image):
    """Extract EXIF data from image"""
    exif_data = {}

    if hasattr(image, '_getexif'):
        exif = image._getexif()
        if exif is not None:
            for tag_id, value in exif.items():
                tag = ExifTags.TAGS.get(tag_id, tag_id)

                # Handle special cases
                if tag == 'DateTime':
                    try:
                        value = datetime.strptime(str(value), '%Y:%m:%d %H:%M:%S')
                    except:
                        pass
                elif tag == 'ExposureTime':
                    if isinstance(value, tuple) and len(value) == 2:
                        value = f"{value[0]}/{value[1]} sec"
                elif tag == 'FNumber':
                    if isinstance(value, tuple) and len(value) == 2:
                        value = f"f/{value[0] / value[1]:.1f}"
                elif tag == 'FocalLength':
                    if isinstance(value, tuple) and len(value) == 2:
                        value = f"{value[0] / value[1]:.1f}mm"

                exif_data[tag] = str(value)

    return exif_data


def image_similarity_comparison():
    st.subheader("Image Similarity Comparison")
    st.write("Compare two images for similarity using various metrics")

    col1, col2 = st.columns(2)

    with col1:
        uploaded_file1 = st.file_uploader("Choose first image", type=['jpg', 'jpeg', 'png', 'bmp'], key="img1")

    with col2:
        uploaded_file2 = st.file_uploader("Choose second image", type=['jpg', 'jpeg', 'png', 'bmp'], key="img2")

    if uploaded_file1 is not None and uploaded_file2 is not None:
        image1 = load_image_from_upload(uploaded_file1)
        image2 = load_image_from_upload(uploaded_file2)

        if image1 and image2:
            col1, col2 = st.columns(2)
            with col1:
                st.image(image1, caption="Image 1", use_column_width=True)
            with col2:
                st.image(image2, caption="Image 2", use_column_width=True)

            # Similarity metrics
            method = st.selectbox("Similarity Method:", [
                "Structural Similarity (SSIM)",
                "Mean Squared Error (MSE)",
                "Histogram Comparison",
                "Feature Matching (ORB)",
                "Perceptual Hash"
            ])

            if st.button("Calculate Similarity"):
                similarity_score = calculate_similarity(image1, image2, method)

                st.subheader("Similarity Results")
                if method == "Structural Similarity (SSIM)":
                    st.metric("SSIM Score", f"{similarity_score:.4f}", help="Range: -1 to 1 (1 = identical)")
                    if similarity_score > 0.9:
                        st.success("Images are very similar")
                    elif similarity_score > 0.7:
                        st.warning("Images are moderately similar")
                    else:
                        st.info("Images are different")

                elif method == "Mean Squared Error (MSE)":
                    st.metric("MSE Score", f"{similarity_score:.2f}", help="Lower values indicate higher similarity")
                    if similarity_score < 100:
                        st.success("Images are very similar")
                    elif similarity_score < 1000:
                        st.warning("Images are moderately similar")
                    else:
                        st.info("Images are different")

                elif method == "Histogram Comparison":
                    st.metric("Histogram Correlation", f"{similarity_score:.4f}", help="Range: 0 to 1 (1 = identical)")
                    if similarity_score > 0.8:
                        st.success("Images have similar color distribution")
                    elif similarity_score > 0.5:
                        st.warning("Images have moderately similar colors")
                    else:
                        st.info("Images have different color distributions")

                elif method == "Feature Matching (ORB)":
                    st.metric("Feature Matches", int(similarity_score), help="Number of matching features found")
                    if similarity_score > 50:
                        st.success("Many matching features found")
                    elif similarity_score > 10:
                        st.warning("Some matching features found")
                    else:
                        st.info("Few or no matching features")

                else:  # Perceptual Hash
                    st.metric("Hash Distance", int(similarity_score), help="Lower values indicate higher similarity")
                    if similarity_score < 5:
                        st.success("Images are perceptually very similar")
                    elif similarity_score < 15:
                        st.warning("Images are perceptually similar")
                    else:
                        st.info("Images are perceptually different")


def calculate_similarity(image1, image2, method):
    """Calculate similarity between two images using specified method"""
    # Resize images to same size for comparison
    size = (256, 256)
    img1_resized = image1.resize(size).convert('RGB')
    img2_resized = image2.resize(size).convert('RGB')

    img1_array = np.array(img1_resized)
    img2_array = np.array(img2_resized)

    if method == "Structural Similarity (SSIM)":
        from skimage.metrics import structural_similarity as ssim

        # Convert to grayscale for SSIM
        img1_gray = cv2.cvtColor(img1_array, cv2.COLOR_RGB2GRAY)
        img2_gray = cv2.cvtColor(img2_array, cv2.COLOR_RGB2GRAY)

        score = ssim(img1_gray, img2_gray)
        return score

    elif method == "Mean Squared Error (MSE)":
        mse = np.mean((img1_array - img2_array) ** 2)
        return mse

    elif method == "Histogram Comparison":
        # Calculate histograms
        hist1 = cv2.calcHist([cv2.cvtColor(img1_array, cv2.COLOR_RGB2BGR)], [0, 1, 2], None, [50, 50, 50],
                             [0, 256, 0, 256, 0, 256])
        hist2 = cv2.calcHist([cv2.cvtColor(img2_array, cv2.COLOR_RGB2BGR)], [0, 1, 2], None, [50, 50, 50],
                             [0, 256, 0, 256, 0, 256])

        # Compare histograms
        correlation = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
        return correlation

    elif method == "Feature Matching (ORB)":
        # Convert to grayscale
        img1_gray = cv2.cvtColor(img1_array, cv2.COLOR_RGB2GRAY)
        img2_gray = cv2.cvtColor(img2_array, cv2.COLOR_RGB2GRAY)

        # Create ORB detector
        orb = cv2.ORB_create()

        # Find keypoints and descriptors
        kp1, des1 = orb.detectAndCompute(img1_gray, None)
        kp2, des2 = orb.detectAndCompute(img2_gray, None)

        if des1 is not None and des2 is not None:
            # Match features
            bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
            matches = bf.match(des1, des2)

            # Sort matches by distance
            matches = sorted(matches, key=lambda x: x.distance)

            return len(matches)
        else:
            return 0

    else:  # Perceptual Hash
        import imagehash

        # Convert PIL images back for hashing
        pil1 = Image.fromarray(img1_array)
        pil2 = Image.fromarray(img2_array)

        hash1 = imagehash.phash(pil1)
        hash2 = imagehash.phash(pil2)

        return hash1 - hash2


def duplicate_detection():
    st.subheader("Duplicate Detection")
    st.write("Find duplicate or similar images in a collection")

    uploaded_files = st.file_uploader(
        "Choose multiple images to check for duplicates",
        type=['jpg', 'jpeg', 'png', 'bmp'],
        accept_multiple_files=True
    )

    if uploaded_files and len(uploaded_files) > 1:
        st.write(f"Analyzing {len(uploaded_files)} images for duplicates...")

        similarity_threshold = st.slider("Similarity Threshold:", 0.0, 1.0, 0.9, 0.05)

        if st.button("Find Duplicates"):
            duplicates = find_duplicates(uploaded_files, similarity_threshold)

            if duplicates:
                st.subheader(f"Found {len(duplicates)} duplicate groups:")

                for i, duplicate_group in enumerate(duplicates):
                    st.write(f"**Group {i + 1}:**")
                    cols = st.columns(len(duplicate_group))

                    for j, (file_idx, similarity) in enumerate(duplicate_group):
                        with cols[j]:
                            image = load_image_from_upload(uploaded_files[file_idx])
                            if image:
                                st.image(image,
                                         caption=f"{uploaded_files[file_idx].name}\nSimilarity: {similarity:.3f}",
                                         use_column_width=True)
                    st.markdown("---")
            else:
                st.success("No duplicates found with the current threshold.")


def find_duplicates(uploaded_files, threshold):
    """Find duplicate images using perceptual hashing"""
    import imagehash

    # Calculate hashes for all images
    hashes = []
    valid_files = []

    for i, uploaded_file in enumerate(uploaded_files):
        try:
            image = load_image_from_upload(uploaded_file)
            if image:
                hash_val = imagehash.phash(image)
                hashes.append(hash_val)
                valid_files.append(i)
        except:
            continue

    # Find duplicates
    duplicates = []
    processed = set()

    for i, hash1 in enumerate(hashes):
        if i in processed:
            continue

        duplicate_group = [(valid_files[i], 1.0)]  # Include self with perfect similarity

        for j, hash2 in enumerate(hashes[i + 1:], i + 1):
            if j in processed:
                continue

            # Calculate similarity (inverse of hash distance)
            distance = hash1 - hash2
            similarity = 1.0 / (1.0 + distance)

            if similarity >= threshold:
                duplicate_group.append((valid_files[j], similarity))
                processed.add(j)

        if len(duplicate_group) > 1:
            duplicates.append(duplicate_group)
            processed.add(i)

    return duplicates


def quality_assessment():
    st.subheader("Quality Assessment")
    st.write("Assess image quality using various metrics")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Quality Assessment", use_column_width=True)

            if st.button("Assess Quality"):
                quality_metrics = assess_image_quality(image)

                st.subheader("Quality Assessment Results")

                # Overall quality score
                overall_score = (
                                        quality_metrics['sharpness_score'] * 0.3 +
                                        quality_metrics['contrast_score'] * 0.2 +
                                        quality_metrics['brightness_score'] * 0.2 +
                                        quality_metrics['noise_score'] * 0.3
                                ) / 100

                st.metric("Overall Quality Score", f"{overall_score:.2f}/1.0")

                # Individual metrics
                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Sharpness", f"{quality_metrics['sharpness_score']:.1f}/100")
                    st.metric("Contrast", f"{quality_metrics['contrast_score']:.1f}/100")

                with col2:
                    st.metric("Brightness", f"{quality_metrics['brightness_score']:.1f}/100")
                    st.metric("Noise Level", f"{quality_metrics['noise_score']:.1f}/100")

                # Detailed analysis
                with st.expander("Detailed Analysis"):
                    st.write(f"**Resolution:** {image.width} × {image.height} pixels")
                    st.write(f"**Sharpness Variance:** {quality_metrics['sharpness_variance']:.2f}")
                    st.write(f"**Contrast Ratio:** {quality_metrics['contrast_ratio']:.2f}")
                    st.write(f"**Mean Brightness:** {quality_metrics['mean_brightness']:.1f}")
                    st.write(f"**Noise Estimate:** {quality_metrics['noise_estimate']:.2f}")

                # Recommendations
                st.subheader("Recommendations")
                if quality_metrics['sharpness_score'] < 50:
                    st.warning("Image appears to be blurry. Consider using sharpening filters.")
                if quality_metrics['contrast_score'] < 40:
                    st.warning("Low contrast detected. Consider adjusting contrast levels.")
                if quality_metrics['brightness_score'] < 30 or quality_metrics['brightness_score'] > 80:
                    st.warning("Brightness levels may need adjustment.")
                if quality_metrics['noise_score'] < 50:
                    st.warning("High noise detected. Consider using noise reduction.")


def assess_image_quality(image):
    """Assess various quality metrics of an image"""
    # Convert to RGB and then to grayscale for analysis
    if image.mode != 'RGB':
        image = image.convert('RGB')

    img_array = np.array(image)
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

    metrics = {}

    # Sharpness (using Laplacian variance)
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    metrics['sharpness_variance'] = laplacian_var
    metrics['sharpness_score'] = min(100, laplacian_var / 10)  # Normalize to 0-100

    # Contrast (using standard deviation)
    contrast_std = np.std(gray)
    metrics['contrast_ratio'] = contrast_std
    metrics['contrast_score'] = min(100, contrast_std / 0.8)  # Normalize to 0-100

    # Brightness (mean pixel value)
    mean_brightness = np.mean(gray)
    metrics['mean_brightness'] = mean_brightness
    # Score brightness (optimal around 128)
    brightness_deviation = abs(mean_brightness - 128) / 128
    metrics['brightness_score'] = max(0, 100 * (1 - brightness_deviation))

    # Noise estimation (using high-frequency content)
    noise_estimate = np.std(cv2.GaussianBlur(gray, (5, 5), 0) - gray)
    metrics['noise_estimate'] = noise_estimate
    metrics['noise_score'] = max(0, 100 - noise_estimate * 2)  # Lower noise = higher score

    return metrics


def face_detection():
    st.subheader("Face Detection")
    st.write("Detect and analyze faces in images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Original Image", use_column_width=True)

            detection_method = st.selectbox("Detection Method:", [
                "OpenCV Haar Cascades",
                "OpenCV DNN",
                "MediaPipe (if available)"
            ])

            confidence_threshold = st.slider("Confidence Threshold:", 0.1, 1.0, 0.5, 0.1)

            if st.button("Detect Faces"):
                faces, annotated_image = detect_faces(image, detection_method, confidence_threshold)

                if faces:
                    st.success(f"Detected {len(faces)} face(s)")

                    # Show annotated image
                    st.image(annotated_image, caption="Faces Detected", use_column_width=True)

                    # Face details
                    st.subheader("Face Details")
                    for i, face in enumerate(faces):
                        st.write(f"**Face {i + 1}:**")
                        st.write(f"  Position: ({face['x']}, {face['y']})")
                        st.write(f"  Size: {face['width']} × {face['height']}")
                        if 'confidence' in face:
                            st.write(f"  Confidence: {face['confidence']:.2f}")
                        st.write("")

                    create_download_button(annotated_image, "faces_detected")
                else:
                    st.info("No faces detected with the current settings.")


def detect_faces(image, method, confidence_threshold):
    """Detect faces in image using specified method"""
    # Convert PIL to OpenCV format
    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)

    faces = []

    if method == "OpenCV Haar Cascades":
        # Load Haar cascade (using default OpenCV data)
        try:
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

            detected_faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )

            for (x, y, w, h) in detected_faces:
                faces.append({
                    'x': int(x),
                    'y': int(y),
                    'width': int(w),
                    'height': int(h)
                })

                # Draw rectangle on image
                cv2.rectangle(img_cv, (x, y), (x + w, y + h), (0, 255, 0), 2)

        except Exception as e:
            st.error(f"Error with Haar cascade detection: {str(e)}")

    elif method == "OpenCV DNN":
        try:
            # Load DNN model (this would require model files in production)
            st.info("DNN face detection requires additional model files that are not available in this environment.")

        except Exception as e:
            st.error(f"Error with DNN detection: {str(e)}")

    else:  # MediaPipe
        try:
            import mediapipe as mp

            mp_face_detection = mp.solutions.face_detection
            mp_drawing = mp.solutions.drawing_utils

            with mp_face_detection.FaceDetection(model_selection=0,
                                                 min_detection_confidence=confidence_threshold) as face_detection:
                # Convert to RGB for MediaPipe
                img_rgb = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
                results = face_detection.process(img_rgb)

                if results.detections:
                    for detection in results.detections:
                        bboxC = detection.location_data.relative_bounding_box
                        ih, iw, _ = img_cv.shape

                        x = int(bboxC.xmin * iw)
                        y = int(bboxC.ymin * ih)
                        w = int(bboxC.width * iw)
                        h = int(bboxC.height * ih)

                        faces.append({
                            'x': x,
                            'y': y,
                            'width': w,
                            'height': h,
                            'confidence': detection.score[0]
                        })

                        # Draw rectangle
                        cv2.rectangle(img_cv, (x, y), (x + w, y + h), (0, 255, 0), 2)

        except ImportError:
            st.error("MediaPipe is not available in this environment.")
        except Exception as e:
            st.error(f"Error with MediaPipe detection: {str(e)}")

    # Convert back to PIL
    annotated_image = Image.fromarray(cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB))

    return faces, annotated_image


def object_recognition():
    st.subheader("Object Recognition")
    st.write("Recognize and classify objects in images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Object Recognition", use_column_width=True)

            st.info(
                "Object recognition typically requires deep learning models like YOLO, SSD, or R-CNN. This would require additional model files and dependencies.")

            # Placeholder for object recognition
            if st.button("Recognize Objects"):
                st.write("**Sample Object Recognition Results:**")
                st.write("In a production environment, this would use models like:")
                st.code("""
                # Example with YOLOv5
                import torch
                model = torch.hub.load('ultralytics/yolov5', 'yolov5s')
                results = model(image)
                results.show()

                # Example with OpenCV DNN
                net = cv2.dnn.readNetFromDarknet('yolo.cfg', 'yolo.weights')
                blob = cv2.dnn.blobFromImage(image, 1/255.0, (416, 416), swapRB=True, crop=False)
                net.setInput(blob)
                outputs = net.forward()
                """)


def barcode_qr_scanning():
    st.subheader("Barcode/QR Code Scanning")
    st.write("Scan and decode barcodes and QR codes from images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Barcode/QR Scanning", use_column_width=True)

            if st.button("Scan Codes"):
                codes = scan_barcodes_qr(image)

                if codes:
                    st.success(f"Found {len(codes)} code(s):")

                    for i, code in enumerate(codes):
                        st.write(f"**Code {i + 1}:**")
                        st.write(f"  Type: {code['type']}")
                        st.write(f"  Data: {code['data']}")
                        st.write(f"  Position: {code['position']}")
                        st.write("")
                else:
                    st.info("No barcodes or QR codes detected in the image.")


def scan_barcodes_qr(image):
    """Scan for barcodes and QR codes in image"""
    try:
        from pyzbar import pyzbar

        # Convert to grayscale for better detection
        gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)

        # Decode barcodes and QR codes
        codes = pyzbar.decode(gray)

        results = []
        for code in codes:
            # Extract information
            code_data = code.data.decode('utf-8')
            code_type = code.type

            # Get position
            x, y, w, h = code.rect
            position = f"({x}, {y}) - {w}×{h}"

            results.append({
                'type': code_type,
                'data': code_data,
                'position': position
            })

        return results

    except ImportError:
        st.error("pyzbar library is required for barcode/QR code scanning. This feature is not available.")
        return []
    except Exception as e:
        st.error(f"Error scanning codes: {str(e)}")
        return []


def image_statistics():
    st.subheader("Image Statistics")
    st.write("Comprehensive statistical analysis of image properties")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Statistical Analysis", use_column_width=True)

            if st.button("Calculate Statistics"):
                stats = calculate_comprehensive_statistics(image)

                # Display statistics in organized sections
                col1, col2 = st.columns(2)

                with col1:
                    st.subheader("Basic Properties")
                    st.write(f"**Dimensions:** {stats['width']} × {stats['height']}")
                    st.write(f"**Total Pixels:** {stats['total_pixels']:,}")
                    st.write(f"**Aspect Ratio:** {stats['aspect_ratio']:.3f}")
                    st.write(f"**Color Mode:** {stats['mode']}")

                    st.subheader("Color Statistics")
                    for channel, values in stats['channel_stats'].items():
                        st.write(f"**{channel} Channel:**")
                        st.write(f"  Mean: {values['mean']:.1f}")
                        st.write(f"  Std Dev: {values['std']:.1f}")
                        st.write(f"  Min: {values['min']}")
                        st.write(f"  Max: {values['max']}")

                with col2:
                    st.subheader("Image Quality Metrics")
                    st.write(f"**Entropy:** {stats['entropy']:.3f}")
                    st.write(f"**Contrast:** {stats['contrast']:.2f}")
                    st.write(f"**Homogeneity:** {stats['homogeneity']:.3f}")
                    st.write(f"**Energy:** {stats['energy']:.3f}")

                    st.subheader("Color Distribution")
                    st.write(f"**Unique Colors:** {stats['unique_colors']:,}")
                    st.write(f"**Color Complexity:** {stats['color_complexity']:.2f}")
                    st.write(f"**Dominant Color:** {stats['dominant_color']}")


def calculate_comprehensive_statistics(image):
    """Calculate comprehensive image statistics"""
    # Convert to RGB
    if image.mode != 'RGB':
        image = image.convert('RGB')

    img_array = np.array(image)

    stats = {
        'width': image.width,
        'height': image.height,
        'total_pixels': image.width * image.height,
        'aspect_ratio': image.width / image.height,
        'mode': image.mode
    }

    # Channel statistics
    stats['channel_stats'] = {}
    channel_names = ['Red', 'Green', 'Blue']

    for i, channel_name in enumerate(channel_names):
        channel_data = img_array[:, :, i].flatten()
        stats['channel_stats'][channel_name] = {
            'mean': float(np.mean(channel_data)),
            'std': float(np.std(channel_data)),
            'min': int(np.min(channel_data)),
            'max': int(np.max(channel_data))
        }

    # Convert to grayscale for texture analysis
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

    # Entropy (measure of randomness)
    hist, _ = np.histogram(gray, bins=256, range=(0, 256))
    hist = hist / np.sum(hist)  # Normalize
    hist = hist[hist > 0]  # Remove zeros
    stats['entropy'] = -np.sum(hist * np.log2(hist))

    # Texture properties using GLCM
    try:
        from skimage.feature import graycomatrix, graycoprops

        # Compute GLCM
        glcm = graycomatrix(gray, distances=[1], angles=[0], levels=256, symmetric=True, normed=True)

        # Calculate texture properties
        stats['contrast'] = float(graycoprops(glcm, 'contrast')[0, 0])
        stats['homogeneity'] = float(graycoprops(glcm, 'homogeneity')[0, 0])
        stats['energy'] = float(graycoprops(glcm, 'energy')[0, 0])

    except ImportError:
        # Fallback calculations
        stats['contrast'] = float(np.std(gray))
        stats['homogeneity'] = 1.0 / (1.0 + np.var(gray))
        stats['energy'] = float(np.sum(gray ** 2)) / stats['total_pixels']

    # Color analysis
    flattened = img_array.reshape(-1, 3)
    unique_colors = len(np.unique(flattened.view(np.dtype((np.void, flattened.dtype.itemsize * 3)))))
    stats['unique_colors'] = unique_colors
    stats['color_complexity'] = unique_colors / stats['total_pixels']

    # Dominant color
    from collections import Counter
    color_tuples = [tuple(pixel) for pixel in flattened]
    dominant = Counter(color_tuples).most_common(1)[0][0]
    stats['dominant_color'] = f"RGB{dominant}"

    return stats


def focus_analysis():
    st.subheader("Focus Analysis")
    st.write("Analyze image sharpness and focus quality")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Focus Analysis", use_column_width=True)

            if st.button("Analyze Focus"):
                focus_metrics = analyze_focus(image)

                st.subheader("Focus Analysis Results")

                # Overall focus score
                overall_focus = (focus_metrics['laplacian_score'] + focus_metrics['sobel_score'] + focus_metrics[
                    'gradient_score']) / 3
                st.metric("Overall Focus Score", f"{overall_focus:.2f}")

                # Individual metrics
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Laplacian Variance", f"{focus_metrics['laplacian_variance']:.2f}")
                    st.metric("Laplacian Score", f"{focus_metrics['laplacian_score']:.2f}/100")

                with col2:
                    st.metric("Sobel Variance", f"{focus_metrics['sobel_variance']:.2f}")
                    st.metric("Sobel Score", f"{focus_metrics['sobel_score']:.2f}/100")

                with col3:
                    st.metric("Gradient Magnitude", f"{focus_metrics['gradient_magnitude']:.2f}")
                    st.metric("Gradient Score", f"{focus_metrics['gradient_score']:.2f}/100")

                # Focus quality assessment
                if overall_focus > 70:
                    st.success("Image appears to be well-focused")
                elif overall_focus > 40:
                    st.warning("Image has moderate focus quality")
                else:
                    st.error("Image appears to be out of focus or blurry")


def analyze_focus(image):
    """Analyze focus quality using multiple methods"""
    # Convert to grayscale
    if image.mode != 'RGB':
        image = image.convert('RGB')

    gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)

    metrics = {}

    # Laplacian variance method
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    laplacian_var = laplacian.var()
    metrics['laplacian_variance'] = laplacian_var
    metrics['laplacian_score'] = min(100, laplacian_var / 50)  # Normalize

    # Sobel operator method
    sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    sobel_combined = np.sqrt(sobel_x ** 2 + sobel_y ** 2)
    sobel_var = sobel_combined.var()
    metrics['sobel_variance'] = sobel_var
    metrics['sobel_score'] = min(100, sobel_var / 100)  # Normalize

    # Gradient magnitude method
    grad_x = cv2.Scharr(gray, cv2.CV_64F, 1, 0)
    grad_y = cv2.Scharr(gray, cv2.CV_64F, 0, 1)
    grad_magnitude = np.sqrt(grad_x ** 2 + grad_y ** 2)
    grad_mean = np.mean(grad_magnitude)
    metrics['gradient_magnitude'] = grad_mean
    metrics['gradient_score'] = min(100, grad_mean / 20)  # Normalize

    return metrics


def noise_analysis():
    st.subheader("Noise Analysis")
    st.write("Analyze noise levels and characteristics in images")

    uploaded_file = st.file_uploader("Choose an image file", type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'])

    if uploaded_file is not None:
        image = load_image_from_upload(uploaded_file)
        if image:
            st.image(image, caption="Image for Noise Analysis", use_column_width=True)

            if st.button("Analyze Noise"):
                noise_metrics = analyze_noise(image)

                st.subheader("Noise Analysis Results")

                # Overall noise assessment
                overall_noise = (noise_metrics['high_freq_noise'] + noise_metrics['local_variance'] + noise_metrics[
                    'noise_estimation']) / 3
                st.metric("Overall Noise Level", f"{overall_noise:.2f}")

                # Individual metrics
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("High Frequency Noise", f"{noise_metrics['high_freq_noise']:.2f}")
                    st.metric("Signal-to-Noise Ratio", f"{noise_metrics['snr']:.2f} dB")

                with col2:
                    st.metric("Local Variance", f"{noise_metrics['local_variance']:.2f}")
                    st.metric("Noise Estimation", f"{noise_metrics['noise_estimation']:.2f}")

                with col3:
                    st.metric("Edge Preservation", f"{noise_metrics['edge_preservation']:.2f}")
                    st.metric("Texture Variance", f"{noise_metrics['texture_variance']:.2f}")

                # Noise assessment
                if overall_noise < 20:
                    st.success("Low noise levels detected")
                elif overall_noise < 50:
                    st.warning("Moderate noise levels detected")
                else:
                    st.error("High noise levels detected - consider noise reduction")


def analyze_noise(image):
    """Analyze various noise characteristics in the image"""
    # Convert to grayscale for analysis
    if image.mode != 'RGB':
        image = image.convert('RGB')

    gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY).astype(np.float64)

    metrics = {}

    # High frequency noise estimation
    kernel = np.array([[0, -1, 0], [-1, 4, -1], [0, -1, 0]])
    high_freq = cv2.filter2D(gray, -1, kernel)
    metrics['high_freq_noise'] = np.std(high_freq)

    # Local variance (noise in homogeneous regions)
    local_mean = cv2.blur(gray, (5, 5))
    local_variance = (gray - local_mean) ** 2
    metrics['local_variance'] = np.mean(local_variance)

    # Noise estimation using Gaussian blur difference
    blurred = cv2.GaussianBlur(gray, (5, 5), 1.0)
    noise_estimate = np.std(gray - blurred)
    metrics['noise_estimation'] = noise_estimate

    # Signal-to-noise ratio estimation
    signal_power = np.mean(gray ** 2)
    noise_power = noise_estimate ** 2
    snr = 10 * np.log10(signal_power / noise_power) if noise_power > 0 else float('inf')
    metrics['snr'] = snr

    # Edge preservation (how much edges are affected by noise)
    edges = cv2.Canny(gray.astype(np.uint8), 50, 150)
    edge_density = np.sum(edges) / edges.size
    metrics['edge_preservation'] = edge_density * 100

    # Texture variance
    metrics['texture_variance'] = np.var(gray)

    return metrics

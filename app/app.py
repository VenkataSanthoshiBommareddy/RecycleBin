import streamlit as st
import tensorflow as tf
import numpy as np
import sys
import hashlib
from pathlib import Path
from PIL import Image, ImageOps

PROJECT_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PROJECT_DIR / "src"))

from recycling_engine import get_disposal_guidance

CLASS_NAMES = [
    "cardboard", "glass", "metal",
    "paper", "plastic", "trash"
]

MODEL_PATH = PROJECT_DIR / "models/mobilenetv2.keras"
CONFIDENCE_THRESHOLD = 0.75

st.set_page_config(
    page_title="RecycleBin",
    page_icon="♻️",
    layout="wide"
)

# Application styling
st.markdown("""
<style>
    .stApp {
        background-color: #f5f8f5;
        color: #24352b;
    }

    h1, h2, h3 {
        color: #176b3a !important;
    }

    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #dce8df;
        padding: 18px;
        border-radius: 12px;
    }

    div[data-testid="stProgress"] > div > div > div {
        background-color: #24874d;
    }

    .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }
</style>
""", unsafe_allow_html=True)

st.title("♻️ RecycleBin")
st.subheader("AI-Powered Waste Disposal Assistant")
st.caption("University of North Texas | Denton, Texas")

st.divider()


@st.cache_resource
def load_model():
    return tf.keras.models.load_model(
        MODEL_PATH, compile=False
    )


# Sidebar
with st.sidebar:
    st.header("RecycleBin")

    st.markdown("### Location")
    st.write("📍 Denton, Texas")

    st.markdown("### Classification Model")
    st.write("MobileNetV2")

    st.markdown("### Confidence Threshold")
    st.write(f"{CONFIDENCE_THRESHOLD:.0%}")

    st.divider()

    st.markdown("### Supported Materials")

    for name in CLASS_NAMES:
        st.write("• " + name.capitalize())

    st.divider()

    st.markdown(
        "[City of Denton Recycling Guidelines]"
        "(https://www.cityofdenton.com/360/Recycling-Program)"
    )


# Image input
st.header("Identify Your Waste")

input_method = st.radio(
    "Choose input method",
    ["Upload Image", "Capture Image"],
    horizontal=True
)

if input_method == "Upload Image":
    uploaded_file = st.file_uploader(
        "Upload a waste image",
        type=["jpg", "jpeg", "png"]
    )
else:
    uploaded_file = st.camera_input(
        "Capture a waste image"
    )


if uploaded_file is not None:

    if not MODEL_PATH.exists():
        st.error("Classification model is unavailable.")
        st.stop()

    image = ImageOps.exif_transpose(
        Image.open(uploaded_file)
    ).convert("RGB")

    image_id = hashlib.sha256(
        uploaded_file.getvalue()
    ).hexdigest()

    model = load_model()

    image_array = tf.image.resize(
        np.array(image), (224, 224)
    ).numpy()

    predictions = model.predict(
        np.expand_dims(image_array, axis=0),
        verbose=0
    )[0]

    predicted_index = int(np.argmax(predictions))

    material = CLASS_NAMES[predicted_index]
    confidence = float(predictions[predicted_index])

    left, right = st.columns(2, gap="large")

    with left:
        st.subheader("Waste Image")
        st.image(image, use_container_width=True)

    with right:
        st.subheader("Classification Results")

        col1, col2 = st.columns(2)

        col1.metric(
            "Detected Material",
            material.capitalize()
        )

        col2.metric(
            "Model Confidence",
            f"{confidence:.1%}"
        )

        st.markdown("#### Classification Probabilities")

        ranked_predictions = sorted(
            zip(CLASS_NAMES, predictions),
            key=lambda x: x[1],
            reverse=True
        )

        for name, probability in ranked_predictions:
            st.write(
                f"{name.capitalize()} — {probability:.1%}"
            )
            st.progress(float(probability))

    st.divider()

    # Material confirmation
    st.header("Disposal Guidance")

    if confidence < CONFIDENCE_THRESHOLD:
        st.warning(
            "The model is uncertain. "
            "Retake the photo or confirm the material."
        )

    confirmed_material = st.selectbox(
        "Confirm or correct the material",
        CLASS_NAMES,
        index=None,
        placeholder="Select material",
        format_func=str.capitalize,
        key=f"material_{image_id}"
    )

    if confirmed_material is not None:

        st.caption(
            f"User-confirmed material: "
            f"{confirmed_material.capitalize()}"
        )

        # Material verified manually by the user
        guidance = get_disposal_guidance(
            confirmed_material,
            confidence,
            threshold=0.0
        )

        if guidance["status"] == "Item Confirmation Required":

            item = st.selectbox(
                "Confirm item type",
                ["Select item"] +
                guidance["accepted_items"] +
                ["Other"],
                key=f"item_{image_id}_{confirmed_material}"
            )

            condition = st.radio(
                "Is the item empty, clean and dry?",
                ["Select condition", "Yes", "No"],
                horizontal=True,
                key=f"condition_{image_id}_{confirmed_material}_{item}"
            )

            if (
                item != "Select item"
                and condition != "Select condition"
            ):

                result = get_disposal_guidance(
                    confirmed_material,
                    confidence,
                    item_type=item,
                    is_clean=(condition == "Yes"),
                    threshold=0.0
                )

                st.markdown("### Recommended Disposal")

                if result["bin"] == "Recycling Bin":
                    st.success("♻️ Recycling Bin")
                else:
                    st.warning(result["status"])

                st.info(result["instruction"])

        else:
            st.warning(guidance["status"])
            st.info(guidance["instruction"])

    st.caption(
        "AI predictions may be incorrect. Confirm the "
        "material, item type and local disposal requirements."
    )

else:
    st.info(
        "Upload or capture a waste image to receive "
        "classification and disposal guidance."
    )

st.divider()

st.caption(
    "RecycleBin | AI-Powered Waste Sorting | "
    "University of North Texas"
)
"""Streamlit interface: upload an earlier and an updated screenshot and see the changed areas boxed."""

import cv2
import streamlit as st

from visual_diff import detect_differences, draw_boxes, load_image


def read_upload(uploaded_file):
    """Decode an uploaded file, or show its error and stop the page."""
    try:
        return load_image(uploaded_file.getvalue())
    except ValueError as error:
        st.error(f"{uploaded_file.name}: {error}")
        st.stop()


def to_rgb(image):
    # OpenCV stores colors as BGR; Streamlit expects RGB.
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


st.set_page_config(page_title="Visual Difference Analysis", layout="wide")
st.title("Visual Difference Analysis")
st.write(
    "Upload two screenshots of the same web page with identical dimensions. "
    "Changed areas are marked with bounding boxes; you decide whether each change "
    "is a defect or an intended update."
)

upload_left, upload_right = st.columns(2)
before_file = upload_left.file_uploader("Earlier version", type=["png", "jpg", "jpeg"])
after_file = upload_right.file_uploader("Updated version", type=["png", "jpg", "jpeg"])

if before_file is None or after_file is None:
    st.info("Upload both screenshots to compare them.")
    st.stop()

before = read_upload(before_file)
after = read_upload(after_file)

try:
    boxes = detect_differences(before, after)
except ValueError as error:
    st.error(str(error))
    st.stop()

if boxes:
    st.success(f"{len(boxes)} changed area(s) found.")
else:
    st.info("No differences found.")

earlier_col, updated_col, detected_col = st.columns(3)
earlier_col.image(to_rgb(before), caption="Earlier version", width="stretch")
updated_col.image(to_rgb(after), caption="Updated version", width="stretch")
detected_col.image(to_rgb(draw_boxes(after, boxes)), caption="Detected differences", width="stretch")

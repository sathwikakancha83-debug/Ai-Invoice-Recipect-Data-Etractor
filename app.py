import streamlit as st
import pytesseract
import re
from PIL import Image
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="AI Invoice & Receipt Data Extractor",
    page_icon="🧾",
    layout="centered"
)

# Application title
st.title("🧾 AI Invoice & Receipt Data Extractor")

st.write(
    "Upload an invoice or receipt image "
    "to automatically extract important information."
)

# Upload invoice or receipt
uploaded_file = st.file_uploader(
    "Upload Invoice / Receipt",
    type=["png", "jpg", "jpeg"]
)

def extract_data(text):

    data = {}

    # Invoice Number
    invoice = re.search(
        r"(?:Invoice\s*(?:No|Number|#)?|Bill\s*No)\s*[:#-]?\s*([A-Z0-9/-]+)",
        text,
        re.IGNORECASE
    )
    data["Invoice Number"] = invoice.group(1) if invoice else "Not Found"

    # Date
    date = re.search(
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        text
    )
    data["Date"] = date.group(0) if date else "Not Found"

    # GST Number
    gst = re.search(
        r"\b\d{2}[A-Z]{5}\d{4}[A-Z][A-Z0-9]Z[A-Z0-9]\b",
        text
    )
    data["GST Number"] = gst.group(0) if gst else "Not Found"

    # Total Amount
    amount = re.findall(
        r"(?:Grand\s*Total|Total\s*Amount|Net\s*Amount|Total)"
        r"\s*[:\-]?\s*(?:Rs\.?|INR|₹)?\s*([\d,]+\.?\d*)",
        text,
        re.IGNORECASE
    )
    data["Total Amount"] = amount[-1] if amount else "Not Found"

    return data


if uploaded_file is not None:

    image = Image.open(uploaded_file)

    st.subheader("Uploaded Invoice / Receipt")
    st.image(image, caption="Uploaded Document", use_container_width=True)

    if st.button("Extract Invoice Details"):

        with st.spinner("Extracting information..."):

            # OCR text extraction
            extracted_text = pytesseract.image_to_string(image)

            # Extract important details
            result = extract_data(extracted_text)

        st.success("Extraction Completed!")

        st.subheader("Extracted Information")

        df = pd.DataFrame(
            result.items(),
            columns=["Field", "Extracted Value"]
        )

        st.table(df)

        st.subheader("Complete Extracted Text")
        st.text_area(
            "OCR Output",
            extracted_text,
            height=200
        )

        # Download extracted data
        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Extracted Data (CSV)",
            data=csv,
            file_name="invoice_data.csv",
            mime="text/csv"
        )
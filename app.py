
import os
import sys
import tempfile
import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from compressor import compress_file

st.set_page_config(
    page_title="Dynamic File Compression Utility",
    page_icon="📦"
)

st.title("📦 Dynamic File Compression Utility")

st.write(
    "Upload a file and let the application automatically "
    "select a suitable compression algorithm."
)

uploaded_file = st.file_uploader("Choose a file")

if uploaded_file is not None:
    st.write("Selected file:", uploaded_file.name)

    if st.button("Compress File"):
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                input_path = os.path.join(
                    temp_dir, os.path.basename(uploaded_file.name)
                )
                output_path = os.path.join(
                    temp_dir, "compressed_file.dfc"
                )

                with open(input_path, "wb") as file:
                    file.write(uploaded_file.getvalue())

                codec = compress_file(input_path, output_path)

                with open(output_path, "rb") as file:
                    compressed_data = file.read()

                st.success(f"Compression successful using {codec.upper()}!")

                st.download_button(
                    label="Download Compressed File",
                    data=compressed_data,
                    file_name=uploaded_file.name + ".dfc",
                    mime="application/octet-stream"
                )

        except Exception as error:
            st.error(f"Compression failed: {error}")

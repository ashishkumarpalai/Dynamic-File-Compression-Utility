
import json
import os
import sys
import tempfile
import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from compressor import compress_file, decompress_file, verify_manifest

st.set_page_config(page_title="Dynamic File Compression Utility", page_icon="📦")
st.title("📦 Dynamic File Compression Utility")
st.caption("Content-aware, lossless file compression with integrity manifests.")

operation = st.radio("Choose Operation", ["Compress", "Decompress", "Verify"])
if operation == "Compress":
    uploaded = st.file_uploader("Choose a file to compress")
    mode = st.selectbox("Compression mode", ["auto", "fast", "balanced", "max", "ndjson"], index=2)
elif operation == "Decompress":
    uploaded = st.file_uploader("Choose a .dfc file to decompress")
else:
    uploaded = st.file_uploader("Choose the matching .dfc file")
    manifest_upload = st.file_uploader("Choose its .dfc.json manifest")

if uploaded and st.button(f"{operation} File"):
    try:
        with tempfile.TemporaryDirectory() as tmp:
            in_path = os.path.join(tmp, os.path.basename(uploaded.name))
            with open(in_path, "wb") as f:
                f.write(uploaded.getvalue())
            if operation == "Compress":
                out_path = os.path.join(tmp, uploaded.name + ".dfc")
                codec = compress_file(in_path, out_path, mode)
                data = open(out_path, "rb").read()
                manifest_path = out_path + ".dfc.json"
                manifest_data = open(manifest_path, "rb").read()
                original = len(uploaded.getvalue())
                compressed = len(data)
                st.success(f"Compression successful using {codec.upper()}.")
                c1, c2 = st.columns(2)
                c1.metric("Original size", f"{original:,} bytes")
                c2.metric("DFC size", f"{compressed:,} bytes")
                st.metric("Space saved", f"{((original-compressed)/original*100):.2f}%" if original else "0.00%")
                st.download_button("Download Compressed File", data, uploaded.name + ".dfc")
                st.download_button("Download DFC Manifest", manifest_data, uploaded.name + ".dfc.json", "application/json")
            elif operation == "Decompress":
                out_name = uploaded.name[:-4] if uploaded.name.lower().endswith(".dfc") else "restored_file"
                out_path = os.path.join(tmp, os.path.basename(out_name))
                codec = decompress_file(in_path, out_path)
                st.success(f"Decompressed using {codec.upper()}.")
                st.download_button("Download Restored File", open(out_path, "rb").read(), os.path.basename(out_name))
            else:
                if "manifest_upload" not in locals() or manifest_upload is None:
                    st.warning("Upload both the DFC file and its matching manifest.")
                else:
                    packed_path = in_path
                    manifest_path = os.path.join(tmp, os.path.basename(manifest_upload.name))
                    with open(manifest_path, "wb") as f:
                        f.write(manifest_upload.getvalue())
                    # verify_manifest expects the manifest beside the compressed artifact.
                    expected_name = os.path.basename(packed_path)
                    manifest = json.loads(open(manifest_path, encoding="utf-8").read())
                    if manifest.get("compressed_file") != expected_name:
                        manifest["compressed_file"] = expected_name
                        with open(manifest_path, "w", encoding="utf-8") as f:
                            json.dump(manifest, f)
                    local_manifest = packed_path + ".dfc.json"
                    with open(local_manifest, "w", encoding="utf-8") as f:
                        json.dump(manifest, f)
                    from compressor import verify_manifest
                    if verify_manifest(local_manifest):
                        st.success("Manifest SHA-256 verification successful.")
                    else:
                        st.error("Manifest verification failed: checksum mismatch.")
    except Exception as exc:
        st.error(f"Processing failed: {exc}")




















# import os
# import sys
# import tempfile
# import streamlit as st

# sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

# from compressor import compress_file, decompress_file

# st.set_page_config(
#     page_title="Dynamic File Compression Utility",
#     page_icon="📦"
# )

# st.title("📦 Dynamic File Compression Utility")

# st.write(
#     "Upload a file to compress or decompress using "
#     "multiple compression algorithms."
# )

# operation = st.radio(
#     "Choose Operation",
#     ["Compress", "Decompress"]
# )

# if operation == "Compress":
#     uploaded_file = st.file_uploader("Choose a file to compress")

#     mode = st.selectbox(
#         "Select Compression Mode",
#         ["fast", "balanced", "max"],
#         index=1
#     )

# else:
#     uploaded_file = st.file_uploader("Choose a .dfc file to decompress")


# if uploaded_file is not None:

#     st.write("Selected file:", uploaded_file.name)

#     button_label = (
#         "Compress File"
#         if operation == "Compress"
#         else "Decompress File"
#     )

#     if st.button(button_label):

#         try:
#             with tempfile.TemporaryDirectory() as temp_dir:

#                 input_path = os.path.join(
#                     temp_dir,
#                     os.path.basename(uploaded_file.name)
#                 )

#                 file_data = uploaded_file.getvalue()

#                 with open(input_path, "wb") as file:
#                     file.write(file_data)

#                 if operation == "Compress":

#                     output_path = os.path.join(
#                         temp_dir,
#                         "compressed_file.dfc"
#                     )

#                     original_size = len(file_data)

#                     codec = compress_file(
#                         input_path,
#                         output_path,
#                         mode
#                     )

#                     with open(output_path, "rb") as file:
#                         compressed_data = file.read()

#                     # Read automatically generated metadata
#                     metadata_path = output_path + ".metadata.json"

#                     with open(metadata_path, "rb") as file:
#                         metadata_data = file.read()

#                     compressed_size = len(compressed_data)

#                     space_saved = original_size - compressed_size

#                     compression_ratio = (
#                         original_size / compressed_size
#                         if compressed_size > 0 else 0
#                     )

#                     saving_percentage = (
#                         (space_saved / original_size) * 100
#                         if original_size > 0 else 0
#                     )

#                     st.success(
#                         f"Compression successful using {codec.upper()}!"
#                     )

#                     st.subheader("Compression Statistics")

#                     col1, col2 = st.columns(2)

#                     col1.metric(
#                         "Original Size",
#                         f"{original_size:,} bytes"
#                     )

#                     col2.metric(
#                         "Compressed Size",
#                         f"{compressed_size:,} bytes"
#                     )

#                     col1.metric(
#                         "Space Saved",
#                         f"{space_saved:,} bytes"
#                     )

#                     col2.metric(
#                         "Space Saved (%)",
#                         f"{saving_percentage:.2f}%"
#                     )

#                     st.write(
#                         f"**Compression Ratio:** {compression_ratio:.2f}:1"
#                     )

#                     st.write(f"**Selected Mode:** {mode.title()}")
#                     st.write(f"**Algorithm:** {codec.upper()}")

#                     st.download_button(
#                         label="Download Compressed File",
#                         data=compressed_data,
#                         file_name=uploaded_file.name + ".dfc",
#                         mime="application/octet-stream"
#                     )

#                     st.download_button(
#                         label="Download Metadata JSON",
#                         data=metadata_data,
#                         file_name=uploaded_file.name + ".metadata.json",
#                         mime="application/json"
#                     )

#                 else:

#                     if not uploaded_file.name.lower().endswith(".dfc"):
#                         st.error("Please upload a .dfc compressed file.")

#                     else:
#                         output_name = uploaded_file.name[:-4]

#                         output_path = os.path.join(
#                             temp_dir,
#                             output_name
#                         )

#                         detected_codec = decompress_file(
#                             input_path,
#                             output_path
#                         )

#                         with open(output_path, "rb") as file:
#                             restored_data = file.read()

#                         st.success(
#                             f"File decompressed successfully using "
#                             f"{detected_codec.upper()}!"
#                         )

#                         st.download_button(
#                             label="Download Decompressed File",
#                             data=restored_data,
#                             file_name=output_name,
#                             mime="application/octet-stream"
#                         )

#         except Exception as error:
#             st.error(f"File processing failed: {error}")

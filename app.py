from io import BytesIO
import pandas as pd
import streamlit as st
from matching import compare

st.title("DataConCile")
st.write("Compare one identifier column from each file. Try the sample or replace both tables.")
a, b = st.columns(2)
uploads = [col.file_uploader(label, type=["csv", "xlsx"]) for col, label in [(a, "Left"), (b, "Right")]]
if any(uploads) and not all(uploads):
    st.info("Add the second file to compare.")
    st.stop()
if all(uploads):
    try:
        tables = [(pd.read_csv if f.name.lower().endswith(".csv") else pd.read_excel)(
            f, dtype=str, keep_default_na=False) for f in uploads]
    except Exception:
        st.error("Could not read both files. Use CSV or XLSX with headers.")
        st.stop()
else:
    tables = [pd.DataFrame({"Reference": items}) for items in [
        ["B101", "Inv-002", "Krishna", "A7", "A7", "", "C9"],
        ["B101", "INV002", "Krishan", "A7", "D2"]]]
keys = [df[col.selectbox(label, df.columns)].fillna("").astype(str).tolist()
        for col, label, df in zip([a, b], ["Left column", "Right column"], tables)]
threshold = st.slider("Minimum similarity (%)", 50, 100, 70) if st.checkbox("Suggest close matches", True) else 0
st.caption("Normalization ignores case, whitespace, hyphens, dots and underscores. "
           "Suggestions are unconfirmed. Their right rows remain unresolved. Keys longer than 50 characters skip suggestions.")
try:
    report = compare(*keys, threshold)
except ValueError as error:
    st.warning(str(error))
    st.stop()
st.dataframe(report, hide_index=True)
output = BytesIO()
with pd.ExcelWriter(output, engine="openpyxl") as writer:
    report.to_excel(writer, index=False)
    for row in writer.sheets["Sheet1"]:
        for cell in row:
            if cell.data_type == "f":
                cell.data_type = "s"
st.download_button("Download comparison", output.getvalue(), "comparison.xlsx")

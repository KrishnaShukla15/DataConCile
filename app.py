from io import BytesIO
import pandas as pd
import streamlit as st
from matching import compare

st.set_page_config(page_title="DataConCile", layout="wide")
st.title("DataConCile")
st.caption("Compare two lists of IDs or names. Use the sample below or upload both files.")
controls, results = st.columns([1, 2.3], gap="large")
controls.subheader("Source files")
a = b = controls
uploads = [col.file_uploader(label, type=["csv", "xlsx"]) for col, label in [(a, "Dataset A"), (b, "Dataset B")]]
if any(uploads) and not all(uploads):
    results.info("Add the second file to compare.")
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
        for col, label, df in zip([a, b], ["Key in A", "Key in B"], tables)]
controls.subheader("Matching")
threshold = controls.slider("Minimum similarity (%)", 50, 100, 70) if controls.checkbox("Suggest close matches", True) else 0
with controls.expander("How matching works"):
    st.write("Normalized keys ignore case, spaces, hyphens, dots and underscores. Check whether these differences matter for your IDs.")
    st.write("Suggestions use edit distance. Keys longer than 50 characters skip suggestions. Repeated keys are held for review.")
try:
    report = compare(*keys, threshold)
except ValueError as error:
    st.warning(str(error))
    st.stop()
report = report.rename(columns={"Left row": "Row A", "Right row": "Row B",
                                "Left key": "Key A", "Right key": "Key B"})
report["Status"] = report.Status.replace({"Left only": "A only", "Right only": "B only"})
colors = {"Exact": "🟢", "Normalized": "🔵", "Review suggestion": "🟡",
          "Duplicate key": "🟠", "Missing key": "🔴", "A only": "⚪", "B only": "⚪"}
counts = report.Status.value_counts()
with results:
    source = "Uploaded files" if all(uploads) else "Sample data"
    st.subheader("Comparison")
    st.caption(f"{source}  ·  A: {len(keys[0]):,} rows  ·  B: {len(keys[1]):,} rows")
    labels = {"Exact": "Exact pairs", "Normalized": "Normalized pairs",
              "Review suggestion": "Suggestions", "Duplicate key": "Duplicate rows"}
    for col, status in zip(st.columns(4), labels):
        col.metric(labels[status], int(counts.get(status, 0)))
    if counts.get("Review suggestion", 0):
        st.caption("Suggestions are unconfirmed. A suggested B record also appears under B only.")
    if not report.empty:
        with st.expander("Report rows by status"):
            st.bar_chart(counts.rename("Rows"), horizontal=True, color="#159B91", height=220)
    selected = st.selectbox("Show rows", ["All statuses"] + [s for s in colors if s in counts])
    shown = report if selected == "All statuses" else report[report.Status == selected]
    display = shown.astype("string").fillna("—").replace("", "—")
    for column in ["Row A", "Row B"]:
        display[column] = shown[column].map(lambda x: "—" if pd.isna(x) else str(int(x)))
    display["Similarity %"] = shown["Similarity %"].map(lambda x: "—" if pd.isna(x) else f"{x:g}")
    display["Status"] = shown.Status.map(colors) + "  " + shown.Status
    st.dataframe(display, hide_index=True, use_container_width=True)
    st.caption(f"Showing {len(shown):,} of {len(report):,} report rows. Excel includes all statuses.")

output = BytesIO()
with pd.ExcelWriter(output, engine="openpyxl") as writer:
    report.to_excel(writer, index=False, freeze_panes=(1, 0))
    sheet = writer.sheets["Sheet1"]
    sheet.auto_filter.ref = sheet.dimensions
    for col, width in zip("ABCDEF", [12, 26, 12, 26, 24, 17]):
        sheet.column_dimensions[col].width = width
    for row in writer.sheets["Sheet1"]:
        for cell in row:
            if cell.data_type == "f":
                cell.data_type = "s"
results.download_button("Download full Excel report", output.getvalue(), "comparison.xlsx", type="primary")

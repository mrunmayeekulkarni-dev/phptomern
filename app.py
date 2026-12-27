import io
import re
import zipfile

import streamlit as st

from generators import express_route, react_component
from scanner import scan_file

SKIP = re.compile(r"(^|/)(vendor|__MACOSX)/")


def scan_zip(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return [
            scan_file(name, archive.read(name).decode("utf-8", errors="replace"))
            for name in archive.namelist()
            if name.lower().endswith(".php") and not SKIP.search(name)
        ]


st.set_page_config(page_title="PHP to MERN", layout="wide")
st.title("PHP to MERN")

upload = st.file_uploader("Project .zip", type="zip")
if upload is None:
    st.stop()

try:
    files = scan_zip(upload.getvalue())
except (zipfile.BadZipFile, RuntimeError, NotImplementedError):
    st.error("Could not read that zip. Check that it is not password-protected or damaged.")
    st.stop()

if not files:
    st.warning("No .php files found.")
    st.stop()

files.sort(key=lambda f: len(f.risks), reverse=True)

col1, col2, col3 = st.columns(3)
col1.metric("PHP files", len(files))
col2.metric("Queries", sum(len(f.queries) for f in files))
col3.metric("Files with risks", sum(bool(f.risks) for f in files))

selected = st.selectbox("File", files, format_func=lambda f: f.path)
for risk in selected.risks:
    st.warning(risk)

express_tab, react_tab = st.tabs(["Express", "React"])
express_tab.code(express_route(selected), language="javascript")
if selected.has_markup:
    react_tab.code(react_component(selected), language="jsx")
else:
    react_tab.caption("No markup in this file.")

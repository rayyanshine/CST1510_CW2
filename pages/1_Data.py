import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

col1, col2 = st.columns([1, 2])
col_pick = col1.selectbox("Search in column", get_columns(conn))
word = col2.text_input("Contains")
if word:
    df = search_records(conn, col_pick, word)

if df.empty:
    st.warning("No rows match your search.")
    st.stop()

lo, hi = float(df["mag"].min()), float(df["mag"].max())
mag_range = st.slider("mag range", lo, hi, (lo, hi))
df = df[df["mag"].between(*mag_range)]

sort_by = st.selectbox("Sort by", df.columns)
desc = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_by, ascending=not desc)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)
conn.close()

# which place has the highest average mag?
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

text_cols = list(df.select_dtypes(exclude="number").columns)
num_cols = [c for c in df.select_dtypes("number").columns if c != "row_id"]

group = st.sidebar.selectbox("Group by (text column)", text_cols)
measure = st.sidebar.selectbox("Measure (number column)", num_cols)

options = sorted(df[group].dropna().unique())
picked = st.sidebar.multiselect(f"Show these {group} values", options, default=options)
df = df[df[group].isin(picked)].dropna(subset=[measure])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

m1, m2, m3 = st.columns(3)
m1.metric("Rows", len(df))
m2.metric(f"Average {measure}", round(df[measure].mean(), 2))
m3.metric(f"Highest {measure}", df[measure].max())

col1, col2 = st.columns(2)
col1.subheader(f"Rows per {group}")
col1.bar_chart(df[group].value_counts())
col2.subheader(f"Average {measure} per {group}")
col2.bar_chart(df.groupby(group)[measure].mean())

st.subheader(f"Every row: {measure}")
st.line_chart(df[measure].reset_index(drop=True))

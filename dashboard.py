# Dashboard to see the results
# run: streamlit run dashboard.py

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Log Anomaly Detection", layout="wide")
st.title("Server Log Anomaly Detection")

df = pd.read_csv("output/results.csv")
errors = pd.read_csv("output/endpoint_errors.csv")
anomalies = df[df["anomaly"] == 1]

# health score = % of minutes that were normal
health = 100 * (1 - len(anomalies) / len(df))

col1, col2, col3, col4 = st.columns(4)
col1.metric("Health score", f"{health:.1f}%")
col2.metric("Total requests", f"{df['requests'].sum():,}")
col3.metric("Error rate", f"{df['errors'].sum() / df['requests'].sum():.2%}")
col4.metric("Anomalies", len(anomalies))

st.subheader("Requests per minute")
st.line_chart(df.set_index("minute")["requests"])

col5, col6 = st.columns(2)
with col5:
    st.subheader("Error rate")
    st.line_chart(df.set_index("minute")["error_rate"])
with col6:
    st.subheader("Average latency (s)")
    st.line_chart(df.set_index("minute")["avg_latency"])

st.subheader("Anomaly alerts")
st.dataframe(anomalies[["minute", "reason", "requests", "error_rate", "avg_latency"]],
             hide_index=True, width="stretch")

col7, col8 = st.columns(2)
with col7:
    st.subheader("Why were minutes flagged?")
    st.bar_chart(anomalies["reason"].value_counts())
with col8:
    st.subheader("Errors by endpoint")
    st.bar_chart(errors.set_index("endpoint")["errors"])

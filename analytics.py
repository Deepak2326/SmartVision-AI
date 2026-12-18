"""Prediction summaries shared by the image and video workspaces."""

import pandas as pd
import plotly.express as px
import streamlit as st


COLORS = ["#22D3EE", "#818CF8", "#10B981", "#FBBF24", "#F472B6", "#60A5FA", "#C084FC"]


def chart(title, figure):
    figure.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Segoe UI, sans-serif", color="#CBD5E1", size=13),
        margin=dict(t=16, b=8, l=8, r=8), height=290, autosize=True,
        hoverlabel=dict(bgcolor="#141D2B", font_color="#F1F5F9"),
    )
    with st.container(key=f"chart-{title.split()[0]}", border=True):
        st.markdown(f"**{title}**")
        st.plotly_chart(figure, theme=None, width="stretch", config={"displaylogo": False})


def distributions(df):
    counts = df["Object"].value_counts().reset_index()
    counts.columns = ["Object", "Count"]

    left, right = st.columns(2)
    with left:
        bars = px.bar(
            counts, x="Object", y="Count", color="Object",
            color_discrete_sequence=COLORS, text_auto=True,
        )
        bars.update_layout(showlegend=False, bargap=0.38, barcornerradius=5)
        bars.update_xaxes(title=None, automargin=True, tickangle=-35 if len(counts) > 4 else 0)
        bars.update_yaxes(title=None, gridcolor="#263244", zeroline=False, tickformat="d",
                          dtick=1 if counts["Count"].max() < 6 else None)
        bars.update_traces(hovertemplate="%{x} · %{y}<extra></extra>", cliponaxis=False)
        chart("Object distribution", bars)

    with right:
        donut = px.pie(counts, names="Object", values="Count", color="Object",
                       color_discrete_sequence=COLORS, hole=0.64)
        donut.update_traces(
            sort=False, textinfo="percent", textposition="inside", insidetextfont_color="#09121F", marker_line=dict(color="#141D2B", width=2),
            hovertemplate="%{label} · %{value} (%{percent})<extra></extra>",
        )
        donut.update_layout(uniformtext_minsize=12, uniformtext_mode="hide", legend=dict(orientation="h", xanchor="center", x=0.5, y=-0.06))
        chart("Class distribution", donut)


def show_analytics(detections):
    df = pd.DataFrame(detections, columns=["Object", "Confidence"])
    avg_confidence = df["Confidence"].mean() if not df.empty else 0

    st.subheader("Detection analytics", anchor=False)
    total, classes, average = st.columns(3)
    total.metric("Total detections", len(df), icon=":material/center_focus_strong:", border=True)
    classes.metric("Unique classes", df["Object"].nunique(), icon=":material/category:", border=True)
    average.metric("Average confidence", f"{avg_confidence:.2f}%", icon=":material/speed:", border=True)

    if df.empty:
        st.info("No objects detected. Try a lower confidence threshold or a clearer input.", icon=":material/info:")
        return

    distributions(df)
    with st.container(key="details", border=True):
        with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
            st.markdown("**Detection details**", width="content")
            st.download_button(
                "Download CSV report", df.to_csv(index=False), file_name="detection_report.csv",
                mime="text/csv", icon=":material/download:", on_click="ignore",
            )
        st.dataframe(
            df, hide_index=True, width="stretch",
            column_config={"Confidence": st.column_config.ProgressColumn(
                "Confidence", min_value=0, max_value=100, format="%.2f%%",
            )},
        )

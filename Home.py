import os
import streamlit as st
import plotly.express as px
import pandas as pd
from utils import INDICATORS, COUNTRIES, wb_series

# ✅ Initialize OpenAI client if API key exists
client = None
try:
    from openai import OpenAI
    api_key = st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY"))
    if api_key:
        client = OpenAI(api_key=api_key)
except Exception as e:
    st.warning(f"⚠️ OpenAI client not initialized: {e}")
    client = None

st.set_page_config(page_title="Storytelling Studio", layout="wide")
st.title("📖 Economic Storytelling Studio")

# --- User input ---
country = st.selectbox("Country", list(COUNTRIES.keys()), index=2)
indicator = st.selectbox("Indicator", list(INDICATORS.keys()), index=0)
start, end = st.slider("Year range", 1960, 2024, (1995, 2023))

# --- Data fetch ---
df = wb_series(COUNTRIES[country], INDICATORS[indicator], start, end)

if df.empty:
    st.warning("No data available for this selection.")
else:
    df_plot = df.reset_index().rename(columns={"date": "Year", "value": indicator})
    fig = px.line(df_plot, x="Year", y=indicator, title=f"{indicator} — {country}", template="plotly_white")
    fig.update_layout(height=420)
    st.plotly_chart(fig, use_container_width=True)

    if st.button("✍️ Generate Story"):
        bullets = [
            f"Country: {country}",
            f"Indicator: {indicator}",
            f"Period: {start}–{end}",
            f"First value: {df_plot[indicator].iloc[0]:,.2f}",
            f"Latest value: {df_plot[indicator].iloc[-1]:,.2f}",
            f"Minimum: {df_plot[indicator].min():,.2f} at {df_plot.loc[df_plot[indicator].idxmin(), 'Year'].year}",
            f"Maximum: {df_plot[indicator].max():,.2f} at {df_plot.loc[df_plot[indicator].idxmax(), 'Year'].year}",
        ]

        prompt = (
            "Write a detailed, insightful economic narrative based on the data below.\n"
            + "\n".join(bullets)
            + "\n\nInstructions:\n"
            "1. Write 4–6 paragraphs (400–600 words).\n"
            "2. Start with a clear description of the trend.\n"
            "3. Compare with regional/global patterns.\n"
            "4. Discuss possible drivers (policy, shocks, demographics).\n"
            "5. Mention implications for the economy/society.\n"
            "6. End with 2–3 bullet-point policy recommendations.\n"
            "7. Keep language clear, engaging, and accessible.\n"
        )

        if client:
            with st.spinner("Generating detailed story..."):
                try:
                    resp = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": "You are an economist and skilled writer."},
                            {"role": "user", "content": prompt},
                        ],
                        max_tokens=900,
                        temperature=0.7,
                    )
                    story = resp.choices[0].message.content
                except Exception as e:
                    story = f"⚠️ Error calling OpenAI API: {e}"
        else:
            story = (
                f"⚠️ No OpenAI API key detected.\n\n"
                f"Fallback: From {start} to {end}, {indicator} in {country} "
                f"changed significantly. Add your `OPENAI_API_KEY` in Streamlit "
                f"Secrets or as an environment variable to enable full storytelling."
            )

        st.markdown(story)

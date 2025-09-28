import os
import streamlit as st
import statsmodels.api as sm
import plotly.express as px
from utils import INDICATORS, COUNTRIES, wb_series

client = None
try:
    from openai import OpenAI
    if st.secrets.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY"):
        client = OpenAI(api_key=st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY")))
except Exception:
    client = None

st.set_page_config(page_title="Policy Simulation Chatbot", layout="wide")
st.title("🧪 Policy Simulation Chatbot")

country = st.selectbox("Country", list(COUNTRIES.keys()), index=2)
outcome = st.selectbox("Outcome (Y)", ["GDP growth (annual %)", "Unemployment (%)"])
lever = st.selectbox("Policy lever (X)", ["Education expenditure (% of GDP)"])
start, end = st.slider("Year range", 1960, 2024, (1995, 2023))

y_df = wb_series(COUNTRIES[country], INDICATORS[outcome], start, end)
x_df = wb_series(COUNTRIES[country], INDICATORS[lever], start, end)

if y_df.empty or x_df.empty:
    st.warning("Not enough data.")
else:
    data = y_df.join(x_df.shift(1), how="inner", lsuffix="_y", rsuffix="_x").dropna()
    data = data.rename(columns={"value_y": "Y", "value_x": "X"})

    fig = px.scatter(data.reset_index(), x="X", y="Y", trendline="ols", title=f"{outcome} vs {lever}")
    st.plotly_chart(fig, use_container_width=True)

    X = sm.add_constant(data["X"])
    model = sm.OLS(data["Y"], X).fit()

    delta = st.number_input(f"Proposed change in {lever} (%)", value=1.0, step=0.5)
    current_x = data["X"].iloc[-1]
    pred_current = model.predict([1, current_x])[0]
    pred_new = model.predict([1, current_x + delta])[0]

    st.metric("Predicted outcome (current)", f"{pred_current:.2f}")
    st.metric("Predicted outcome (after change)", f"{pred_new:.2f}")
    st.metric("Impact ΔY", f"{(pred_new - pred_current):+.2f}")

    if st.button("🧠 Explain with AI"):
        text = f"Country: {country}, outcome: {outcome}, lever: {lever}, ΔX={delta}. Regression slope={model.params['X']:.3f}."
        if client:
            try:
                resp = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "system", "content": "You are a policy analyst."},
                              {"role": "user", "content": text}],
                    max_tokens=400,
                )
                st.markdown(resp.choices[0].message.content)
            except Exception as e:
                st.info(f"AI explanation unavailable: {e}")
        else:
            st.info("No OpenAI key configured.")

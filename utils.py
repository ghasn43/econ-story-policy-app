import pandas as pd
import requests

INDICATORS = {
    "GDP (current US$)": "NY.GDP.MKTP.CD",
    "GDP growth (annual %)": "NY.GDP.MKTP.KD.ZG",
    "Inflation (CPI %)": "FP.CPI.TOTL.ZG",
    "Unemployment (%)": "SL.UEM.TOTL.ZS",
    "Education expenditure (% of GDP)": "SE.XPD.TOTL.GD.ZS",
    "Literacy rate (% of adults 15+)": "SE.ADT.LITR.ZS"
}

COUNTRIES = {
    "United Arab Emirates": "ARE",
    "United States": "USA",
    "Jordan": "JOR",
    "Saudi Arabia": "SAU",
    "Qatar": "QAT",
    "Egypt": "EGY",
    "United Kingdom": "GBR",
    "Germany": "DEU",
    "France": "FRA"
}

def wb_series(country_code: str, indicator_code: str, start: int = 1990, end: int = 2023) -> pd.DataFrame:
    url = f"http://api.worldbank.org/v2/country/{country_code}/indicator/{indicator_code}?date={start}:{end}&format=json&per_page=10000"
    r = requests.get(url, timeout=30)
    if r.status_code != 200:
        return pd.DataFrame()
    j = r.json()
    if not j or len(j) < 2 or j[1] is None:
        return pd.DataFrame()
    df = pd.DataFrame(j[1])[['date','value']].dropna()
    if df.empty: 
        return pd.DataFrame()
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date').sort_index()
    df.columns = ['value']
    return df

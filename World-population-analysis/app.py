import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="World Population Analysis", layout="wide")

st.title("🌍 World Population Analysis")
st.write("Explore population data across countries and continents.")

uploaded_file = st.file_uploader(
    "Upload World Population Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.subheader("Dataset Preview")
    st.dataframe(df, use_container_width=True)

    country_col = next(
        (c for c in ["Country/Territory", "Country", "country"]
         if c in df.columns), None
    )

    continent_col = next(
        (c for c in ["Continent", "continent"]
         if c in df.columns), None
    )

    population_cols = [
        c for c in df.columns if "population" in c.lower()
    ]

    if not country_col or not population_cols:
        st.error("Dataset must contain a country and population column.")
        st.stop()

    population_col = sorted(
        population_cols,
        key=lambda x: int("".join(filter(str.isdigit, x)) or 0)
    )[-1]

    df[population_col] = pd.to_numeric(
        df[population_col].astype(str).str.replace(",", ""),
        errors="coerce"
    )

    st.sidebar.header("Filters")

    if continent_col:
        continents = ["All"] + sorted(
            df[continent_col].dropna().unique().tolist()
        )
        selected = st.sidebar.selectbox("Select Continent", continents)

        if selected != "All":
            df = df[df[continent_col] == selected]

    countries = st.sidebar.multiselect(
        "Select Countries",
        sorted(df[country_col].dropna().unique()),
        default=sorted(df[country_col].dropna().unique())
    )

    df = df[df[country_col].isin(countries)]

    if df.empty:
        st.warning("No data available for the selected filters.")
        st.stop()

    st.subheader("Population Statistics")

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Population", f"{df[population_col].sum():,.0f}")
    c2.metric("Average Population", f"{df[population_col].mean():,.0f}")
    c3.metric("Number of Countries", df[country_col].nunique())

    st.subheader("Top Populated Countries")

    top = df.nlargest(10, population_col)

    fig = px.bar(
        top,
        x=country_col,
        y=population_col,
        color=country_col,
        title="Top 10 Countries by Population"
    )
    st.plotly_chart(fig, use_container_width=True)

    if continent_col:
        st.subheader("Population by Continent")

        grouped = df.groupby(continent_col)[population_col].sum().reset_index()

        fig2 = px.pie(
            grouped,
            names=continent_col,
            values=population_col,
            title="Population Distribution"
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Population Comparison")

    fig3 = px.histogram(
        df,
        x=population_col,
        title="Population Distribution Across Countries"
    )
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Download Filtered Dataset")

    st.download_button(
        "Download CSV",
        df.to_csv(index=False),
        "filtered_population.csv",
        "text/csv"
    )

else:
    st.info("Please upload a World Population CSV or Excel dataset.")

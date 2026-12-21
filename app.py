import streamlit as st
import pandas as pd
import plotly.express as px

# Бет параметрлері
st.set_page_config(
    page_title="Sales Analytics",
    page_icon="📊",
    layout="wide"
)

# Дизайн
st.title("📊 SALES ANALYTICS DASHBOARD")
st.caption("Интернет-дүкеннің сатылымдарын аналитикалық талдау")
st.divider()

# CSV файл жүктеу
uploaded_file = st.file_uploader(
    "📂 CSV файлын жүктеңіз",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    # Деректерді тексеру
    required_columns = [
        "date", "product", "category",
        "city", "quantity", "price"
    ]

    if not all(col in df.columns for col in required_columns):
        st.error("CSV файлында қажетті бағандар жоқ!")
        st.stop()

    # Деректерді өңдеу
    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    )
    df["quantity"] = pd.to_numeric(
        df["quantity"], errors="coerce"
    )
    df["price"] = pd.to_numeric(
        df["price"], errors="coerce"
    )

    df = df.dropna(subset=required_columns)

    df = df[
        (df["quantity"] >= 0) &
        (df["price"] >= 0)
    ].copy()

    if df.empty:
        st.warning("Талдауға жарамды деректер жоқ!")
        st.stop()

    # Жалпы табысты есептеу
    df["revenue"] = (
        df["quantity"] * df["price"]
    )

    # Сүзгі
    st.sidebar.header("🔎 Сүзгі параметрлері")

    cities = st.sidebar.multiselect(
        "Қаланы таңдаңыз",
        df["city"].unique(),
        default=df["city"].unique()
    )

    categories = st.sidebar.multiselect(
        "Санатты таңдаңыз",
        df["category"].unique(),
        default=df["category"].unique()
    )

    filtered_df = df[
        (df["city"].isin(cities)) &
        (df["category"].isin(categories))
    ]

    if filtered_df.empty:
        st.warning("Таңдалған сүзгілер бойынша дерек жоқ!")
        st.stop()

    # KPI көрсеткіштері
    total_revenue = filtered_df["revenue"].sum()
    total_quantity = filtered_df["quantity"].sum()
    total_orders = len(filtered_df)
    average_revenue = filtered_df["revenue"].mean()

    st.subheader("📈 Негізгі көрсеткіштер")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Жалпы табыс",
        f"{total_revenue:,.0f} ₸"
    )

    col2.metric(
        "Сатылған тауар",
        f"{total_quantity:,.0f}"
    )

    col3.metric(
        "Тапсырыс саны",
        total_orders
    )

    col4.metric(
        "Орташа сатылым",
        f"{average_revenue:,.0f} ₸"
    )

    st.divider()

    # Диаграммалар
    st.subheader("📊 Сатылым аналитикасы")

    left, right = st.columns(2)

    with left:
        category_data = (
            filtered_df.groupby("category")["revenue"]
            .sum()
            .reset_index()
        )

        fig1 = px.pie(
            category_data,
            names="category",
            values="revenue",
            title="Санаттар бойынша табыс",
            hole=0.4
        )

        st.plotly_chart(
            fig1,
            use_container_width=True
        )

    with right:
        city_data = (
            filtered_df.groupby("city")["revenue"]
            .sum()
            .reset_index()
        )

        fig2 = px.bar(
            city_data,
            x="city",
            y="revenue",
            color="city",
            title="Қалалар бойынша сатылым",
            labels={
                "city": "Қала",
                "revenue": "Табыс (₸)"
            }
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    # Уақыт бойынша сатылым
    st.subheader("📅 Сатылым динамикасы")

    daily_data = (
        filtered_df.groupby("date")["revenue"]
        .sum()
        .reset_index()
    )

    fig3 = px.line(
        daily_data,
        x="date",
        y="revenue",
        markers=True,
        title="Күндер бойынша табыс"
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

    # Толық деректер кестесі
    st.subheader("📋 Деректер кестесі")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    # Ең көп табыс әкелген тауар
    product_data = (
        filtered_df.groupby("product")["revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    st.subheader("🏆 Ең табысты тауар")

    st.success(
        f"{product_data.idxmax()} — "
        f"{product_data.max():,.0f} ₸"
    )

    # CSV жүктеп алу
    csv = filtered_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="⬇️ Талдау нәтижесін жүктеу",
        data=csv,
        file_name="sales_analysis.csv",
        mime="text/csv"
    )

else:
    st.info(
        "Жұмысты бастау үшін CSV файлын жүктеңіз."
    )

    st.write(
        "Dashboard CSV файлындағы деректерді "
        "автоматты түрде талдайды."
    )

# III. ПРАКТИКАЛЫҚ ЖҰМЫСҚА АРНАЛҒАН ТАПСЫРМАЛАР (1–20)
import streamlit as st
import pandas as pd
import plotly.express as px


def show_tasks():
    """1–20 тапсырмаларды экранға шығарады (app.py ішінен шақырылады)."""
    st.title("📝 Практикалық тапсырмалар")

    # Тапсырма 1. CSV файлды жүктеу мүмкіндігін жасаңыз.
    # Файлдағы барлық ақпаратты экранға шығарыңыз.
    st.subheader("Тапсырма 1")

    uploaded_file = st.file_uploader(
        "CSV файлын таңдаңыз",
        type=["csv"]
    )

    # Файл жүктелмесе, sales.csv автоматты түрде ашылады
    if uploaded_file is None:
        uploaded_file = "sales.csv"

    df = pd.read_csv(uploaded_file)
    st.dataframe(df)

    # Тапсырма 2. Кестенің алғашқы 10 жолын көрсетіңіз.
    st.subheader("Тапсырма 2")
    st.dataframe(df.head(10))

    # Тапсырма 3. Кестедегі барлық бағандардың атауларын шығарыңыз.
    st.subheader("Тапсырма 3")
        columns_df = pd.DataFrame({
        "№": range(1, len(df.columns) + 1),
        "Баған атауы": df.columns
    })
    st.dataframe(columns_df, hide_index=True)

    # Тапсырма 4. Деректердің жалпы санын көрсетіңіз.
    st.subheader("Тапсырма 4")
    st.write("Деректердің жалпы саны:", len(df))

    # Тапсырма 5. Тауарлардың жалпы санын есептеңіз.
    st.subheader("Тапсырма 5")
    st.write("Тауарлардың жалпы саны:", df["quantity"].sum())

    # Тапсырма 6. Ең қымбат тауарды анықтаңыз.
    st.subheader("Тапсырма 6")
    expensive = df.loc[df["price"].idxmax()]
    st.write("Ең қымбат тауар:", expensive["product"], "-", expensive["price"], "₸")

    # Тапсырма 7. Ең арзан тауарды анықтаңыз.
    st.subheader("Тапсырма 7")
    cheap = df.loc[df["price"].idxmin()]
    st.write("Ең арзан тауар:", cheap["product"], "-", cheap["price"], "₸")

    # Тапсырма 8. Тауарлардың орташа бағасын есептеңіз.
    st.subheader("Тапсырма 8")
    st.write("Орташа баға:", round(df["price"].mean(), 2), "₸")

    # Тапсырма 9. Бағасы 50 000 теңгеден жоғары тауарларды көрсетіңіз.
    st.subheader("Тапсырма 9")
    expensive_df = df[df["price"] > 50000]
    st.dataframe(expensive_df)

    # Тапсырма 10. Тауарларды бағасы бойынша кему ретімен сұрыптаңыз.
    st.subheader("Тапсырма 10")
    sorted_df = df.sort_values(
        by="price",
        ascending=False
    )
    st.dataframe(sorted_df)

    # Тапсырма 11. Қала бойынша сүзгі жасаңыз.
    st.subheader("Тапсырма 11")
    city = st.selectbox(
        "Қаланы таңдаңыз",
        df["city"].unique()
    )
    st.dataframe(df[df["city"] == city])

    # Тапсырма 12. Санат бойынша сүзгі жасаңыз.
    st.subheader("Тапсырма 12")
    categories = st.multiselect(
        "Санаттарды таңдаңыз",
        df["category"].unique()
    )
    st.dataframe(df[df["category"].isin(categories)])

    # Тапсырма 13. Жалпы табысты есептеп, st.metric() арқылы көрсетіңіз.
    st.subheader("Тапсырма 13")
    df["revenue"] = df["quantity"] * df["price"]
    st.metric(
        label="Жалпы табыс",
        value=f"{df['revenue'].sum():,.0f} ₸"
    )

    # Тапсырма 14. Қалалар бойынша сатылым диаграммасын жасаңыз.
    st.subheader("Тапсырма 14")
    city_data = df.groupby("city")["revenue"].sum().reset_index()
    st.bar_chart(city_data, x="city", y="revenue")

    # Тапсырма 15. Санаттар бойынша дөңгелек диаграмма жасаңыз.
    st.subheader("Тапсырма 15")
    category_data = df.groupby("category")["revenue"].sum().reset_index()
    fig = px.pie(
        category_data,
        names="category",
        values="revenue"
    )
    st.plotly_chart(fig)

    # Тапсырма 16. Күндер бойынша сатылым динамикасын көрсетіңіз.
    st.subheader("Тапсырма 16")
    daily_data = df.groupby("date")["revenue"].sum().reset_index()
    st.line_chart(daily_data, x="date", y="revenue")

    # Тапсырма 17. Ең көп сатылған тауарды анықтаңыз.
    st.subheader("Тапсырма 17")
    product_quantity = df.groupby("product")["quantity"].sum()
    st.write(
        "Ең көп сатылған тауар:",
        product_quantity.idxmax(),
        "-",
        product_quantity.max(),
        "дана"
    )

    # Тапсырма 18. Dashboard-қа кемінде 4 KPI көрсеткішін орналастырыңыз.
    st.subheader("Тапсырма 18")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Жалпы табыс", f"{df['revenue'].sum():,.0f} ₸")
    col2.metric("Сатылған тауар", df["quantity"].sum())
    col3.metric("Тапсырыс саны", len(df))
    col4.metric("Орташа сатылым", f"{df['revenue'].mean():,.0f} ₸")

    # Тапсырма 19. Dashboard-тың дизайнын өзгертіңіз:
    # тақырып, түстер, бағандар, диаграммалар.
    st.subheader("Тапсырма 19")
    st.title("🛒 Интернет-дүкен Dashboard")
    left, right = st.columns(2)
    with left:
        fig2 = px.bar(
            city_data,
            x="city",
            y="revenue",
            color="city",
            title="Қалалар бойынша сатылым",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig2, use_container_width=True)
    with right:
        fig3 = px.pie(
            category_data,
            names="category",
            values="revenue",
            title="Санаттар бойынша табыс",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        st.plotly_chart(fig3, use_container_width=True)

    # Тапсырма 20. Дайын Dashboard нәтижесін CSV файлы ретінде жүктеу мүмкіндігін қосыңыз.
    st.subheader("Тапсырма 20")
    csv = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="⬇️ Нәтижені жүктеу",
        data=csv,
        file_name="result.csv",
        mime="text/csv"
    )


# Файлды жеке іске қосқанда: streamlit run tapsyrmalar.py
if __name__ == "__main__":
    st.set_page_config(
        page_title="Тапсырмалар",
        page_icon="📝",
        layout="wide"
    )
    show_tasks()
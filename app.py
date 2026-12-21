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

# KPI карточкалары үшін орын (беттің басында)
kpi_container = st.container()

# Қажетті бағандар
required_columns = [
    "date", "product", "category",
    "city", "quantity", "price"
]

# CSV файлдарын жүктеу (бірнеше файл таңдауға болады)
uploaded_files = st.file_uploader(
    "📂 CSV файлдарын жүктеңіз (бірнеше файл таңдауға болады)",
    type=["csv"],
    accept_multiple_files=True
)

# Файл жүктелмесе, sales.csv автоматты түрде ашылады
if not uploaded_files:
    df = pd.read_csv("sales.csv")
else:
    tables = []

    for file in uploaded_files:
        table = pd.read_csv(file)

        # Әр файлды тексеру: қажетті бағандар жоқ болса, файл өткізіліп жіберіледі
        if not all(col in table.columns for col in required_columns):
            st.error(f"{file.name} файлында қажетті бағандар жоқ! Бұл файл есепке алынбайды.")
            continue

        tables.append(table)

    if not tables:
        st.stop()

    # Барлық файлдарды бір кестеге біріктіру
    df = pd.concat(tables, ignore_index=True)

    st.info(f"Біріктірілген файлдар: {len(tables)}, барлық жолдар: {len(df)}")

# Өңделмеген бастапқы кесте (Тапсырма 1–4 үшін)
raw_df = df.copy()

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

with kpi_container:
    st.subheader("📈 Негізгі көрсеткіштер")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Жалпы табыс",
        f"{total_revenue:,.0f} ₸",
        border=True
    )

    col2.metric(
        "Сатылған тауар",
        f"{total_quantity:,.0f}",
        border=True
    )

    col3.metric(
        "Тапсырыс саны",
        total_orders,
        border=True
    )

    col4.metric(
        "Орташа сатылым",
        f"{average_revenue:,.0f} ₸",
        border=True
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

# =====================================================
# III. ПРАКТИКАЛЫҚ ТАПСЫРМАЛАР (1–20)
# =====================================================
st.divider()
st.header("📝 Практикалық тапсырмалар")

# Тапсырма 1. CSV файлды жүктеу мүмкіндігін жасаңыз.
# Файлдағы барлық ақпаратты экранға шығарыңыз.
with st.expander("Тапсырма 1. CSV файлды жүктеу және барлық ақпаратты шығару"):
    st.write("Файлдар беттің басындағы «CSV файлдарын жүктеңіз» батырмасы арқылы жүктеледі. "
             "Бірнеше файл таңдалса, олар бір кестеге біріктіріледі.")
    st.dataframe(raw_df)

# Тапсырма 2. Кестенің алғашқы 10 жолын көрсетіңіз.
with st.expander("Тапсырма 2. Алғашқы 10 жол"):
    st.dataframe(raw_df.head(10))

# Тапсырма 3. Кестедегі барлық бағандардың атауларын шығарыңыз.
with st.expander("Тапсырма 3. Бағандардың атаулары"):
    st.dataframe(
        pd.DataFrame({"Баған атауы": raw_df.columns}),
        hide_index=True
    )

# Тапсырма 4. Деректердің жалпы санын көрсетіңіз.
with st.expander("Тапсырма 4. Деректердің жалпы саны"):
    st.write("Деректердің жалпы саны:", len(raw_df))

# Тапсырма 5. Тауарлардың жалпы санын есептеңіз.
with st.expander("Тапсырма 5. Тауарлардың жалпы саны"):
    st.write("Тауарлардың жалпы саны:", int(df["quantity"].sum()))

# Тапсырма 6. Ең қымбат тауарды анықтаңыз.
with st.expander("Тапсырма 6. Ең қымбат тауар"):
    expensive = df.loc[df["price"].idxmax()]
    st.write("Ең қымбат тауар:", expensive["product"], "-", f"{expensive['price']:,.0f} ₸")

# Тапсырма 7. Ең арзан тауарды анықтаңыз.
with st.expander("Тапсырма 7. Ең арзан тауар"):
    cheap = df.loc[df["price"].idxmin()]
    st.write("Ең арзан тауар:", cheap["product"], "-", f"{cheap['price']:,.0f} ₸")

# Тапсырма 8. Тауарлардың орташа бағасын есептеңіз.
with st.expander("Тапсырма 8. Орташа баға"):
    st.write("Орташа баға:", f"{df['price'].mean():,.2f} ₸")

# Тапсырма 9. Бағасы 50 000 теңгеден жоғары тауарларды көрсетіңіз.
with st.expander("Тапсырма 9. Бағасы 50 000 ₸-ден жоғары тауарлар"):
    st.dataframe(df[df["price"] > 50000])

# Тапсырма 10. Тауарларды бағасы бойынша кему ретімен сұрыптаңыз.
with st.expander("Тапсырма 10. Бағасы бойынша кему ретімен сұрыптау"):
    st.dataframe(df.sort_values(by="price", ascending=False))

# Тапсырма 11. Қала бойынша сүзгі жасаңыз.
with st.expander("Тапсырма 11. Қала бойынша сүзгі"):
    st.write("Сол жақ панельдегі «Қаланы таңдаңыз» сүзгісі (st.sidebar.multiselect).")
    st.write("Таңдалған қалалар:", cities)

# Тапсырма 12. Санат бойынша сүзгі жасаңыз.
with st.expander("Тапсырма 12. Санат бойынша сүзгі"):
    st.write("Сол жақ панельдегі «Санатты таңдаңыз» сүзгісі (st.sidebar.multiselect).")
    st.write("Таңдалған санаттар:", categories)

# Тапсырма 13. Жалпы табысты есептеп, st.metric() арқылы көрсетіңіз.
with st.expander("Тапсырма 13. Жалпы табыс – st.metric()"):
    st.metric("Жалпы табыс", f"{total_revenue:,.0f} ₸")

# Тапсырма 14. Қалалар бойынша сатылым диаграммасын жасаңыз.
with st.expander("Тапсырма 14. Қалалар бойынша сатылым диаграммасы"):
    st.write("Жоғарыдағы «Қалалар бойынша сатылым» бағандық диаграммасы (px.bar).")

# Тапсырма 15. Санаттар бойынша дөңгелек диаграмма жасаңыз.
with st.expander("Тапсырма 15. Санаттар бойынша дөңгелек диаграмма"):
    st.write("Жоғарыдағы «Санаттар бойынша табыс» дөңгелек диаграммасы (px.pie).")

# Тапсырма 16. Күндер бойынша сатылым динамикасын көрсетіңіз.
with st.expander("Тапсырма 16. Күндер бойынша сатылым динамикасы"):
    st.write("Жоғарыдағы «Күндер бойынша табыс» сызықтық диаграммасы (px.line).")

# Тапсырма 17. Ең көп сатылған тауарды анықтаңыз.
with st.expander("Тапсырма 17. Ең көп сатылған тауар"):
    product_quantity = filtered_df.groupby("product")["quantity"].sum()
    st.write(
        "Ең көп сатылған тауар:",
        product_quantity.idxmax(),
        "-",
        int(product_quantity.max()),
        "дана"
    )

# Тапсырма 18. Dashboard-қа кемінде 4 KPI көрсеткішін орналастырыңыз.
with st.expander("Тапсырма 18. 4 KPI көрсеткіші"):
    st.write("Беттің басындағы 4 KPI карточкасы: жалпы табыс, сатылған тауар, "
             "тапсырыс саны, орташа сатылым (st.columns(4) + st.metric()).")

# Тапсырма 19. Dashboard-тың дизайнын өзгертіңіз:
# тақырып, түстер, бағандар, диаграммалар.
with st.expander("Тапсырма 19. Dashboard дизайны"):
    st.write("Тақырып пен сипаттама, KPI карточкалары беттің басында және жиектемемен "
             "(border=True), диаграммалар екі бағанда, дөңгелек диаграмма сақина түрінде (hole=0.4), "
             "қалалар әр түрлі түспен (color=\"city\").")

# Тапсырма 20. Дайын Dashboard нәтижесін CSV файлы ретінде жүктеу мүмкіндігін қосыңыз.
with st.expander("Тапсырма 20. Нәтижені CSV ретінде жүктеу"):
    st.write("Жоғарыдағы «⬇️ Талдау нәтижесін жүктеу» батырмасы (st.download_button).")

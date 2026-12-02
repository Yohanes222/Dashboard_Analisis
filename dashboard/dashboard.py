import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# ==================================================
# KONFIGURASI HALAMAN
# ==================================================
st.set_page_config(
    page_title="E-Commerce Analysis Dashboard",
    page_icon="🛒",
    layout="wide"
)

# ==================================================
# LOAD DATA
# ==================================================
monthly_summary = pd.read_csv(
    os.path.join(BASE_DIR, "monthly_summary.csv")
)

top_order_categories = pd.read_csv(
    os.path.join(BASE_DIR, "top_order_categories.csv")
)

top_revenue_categories = pd.read_csv(
    os.path.join(BASE_DIR, "top_revenue_categories.csv")
)

# ==================================================
# HEADER
# ==================================================
st.title("🛒 E-Commerce Public Dataset Dashboard")
st.markdown(
    """
    Dashboard ini menampilkan hasil analisis E-Commerce Public Dataset
    untuk melihat tren penjualan serta performa kategori produk.
    """
)

# ==================================================
# KPI
# ==================================================
total_orders = monthly_summary["total_orders"].sum()
total_revenue = monthly_summary["total_revenue"].sum()

top_category_revenue = top_revenue.iloc[0]["product_category_name_english"]
top_category_orders = top_orders.iloc[0]["product_category_name_english"]

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Orders", f"{total_orders:,.0f}")

with col2:
    st.metric("Total Revenue", f"R$ {total_revenue:,.2f}")

with col3:
    st.metric("Top Revenue Category", top_category_revenue)

with col4:
    st.metric("Top Order Category", top_category_orders)

st.divider()

# ==================================================
# VISUALISASI 1
# ==================================================
st.subheader("📈 Monthly Orders Trend")

fig, ax = plt.subplots(figsize=(12,5))

sns.lineplot(
    data=monthly_summary,
    x="year_month",
    y="total_orders",
    marker="o",
    ax=ax
)

plt.xticks(rotation=45)
plt.xlabel("Month")
plt.ylabel("Total Orders")
plt.title("Monthly Orders Trend")

st.pyplot(fig)

st.markdown("""
**Insight:**
- Jumlah pesanan menunjukkan tren yang meningkat dari waktu ke waktu.
- Terdapat beberapa periode yang mengalami lonjakan transaksi.
- Pertumbuhan ini mengindikasikan meningkatnya aktivitas pelanggan pada platform e-commerce.
""")

# ==================================================
# VISUALISASI 2
# ==================================================
st.subheader("💰 Monthly Revenue Trend")

fig, ax = plt.subplots(figsize=(12,5))

sns.lineplot(
    data=monthly_summary,
    x="year_month",
    y="total_revenue",
    marker="o",
    color="green",
    ax=ax
)

plt.xticks(rotation=45)
plt.xlabel("Month")
plt.ylabel("Revenue (BRL)")
plt.title("Monthly Revenue Trend")

st.pyplot(fig)

st.markdown("""
**Insight:**
- Revenue mengalami peningkatan seiring pertumbuhan jumlah pesanan.
- Kenaikan revenue menunjukkan perkembangan bisnis yang positif selama periode pengamatan.
""")

# ==================================================
# TOP REVENUE CATEGORY
# ==================================================
st.subheader("🏆 Top 10 Product Categories by Revenue")

fig, ax = plt.subplots(figsize=(12,6))

sns.barplot(
    data=top_revenue,
    x="total_revenue",
    y="product_category_name_english",
    palette="Blues_r",
    ax=ax
)

plt.xlabel("Revenue")
plt.ylabel("Category")
plt.title("Top 10 Product Categories by Revenue")

st.pyplot(fig)

st.markdown("""
**Insight:**
- Beberapa kategori produk memberikan kontribusi pendapatan yang jauh lebih besar dibanding kategori lainnya.
- Kategori tersebut berpotensi menjadi fokus utama strategi pemasaran dan pengembangan produk.
""")

# ==================================================
# TOP ORDER CATEGORY
# ==================================================
st.subheader("📦 Top 10 Product Categories by Number of Orders")

fig, ax = plt.subplots(figsize=(12,6))

sns.barplot(
    data=top_orders,
    x="total_orders",
    y="product_category_name_english",
    palette="Greens_r",
    ax=ax
)

plt.xlabel("Number of Orders")
plt.ylabel("Category")
plt.title("Top 10 Product Categories by Orders")

st.pyplot(fig)

st.markdown("""
**Insight:**
- Kategori dengan jumlah pesanan tertinggi menunjukkan tingkat permintaan pelanggan yang tinggi.
- Kategori-kategori ini perlu mendapatkan perhatian khusus dalam pengelolaan stok dan logistik.
""")

# ==================================================
# KESIMPULAN
# ==================================================
st.divider()

st.subheader("📋 Conclusion")

st.write("""
1. Jumlah pesanan dan pendapatan menunjukkan tren pertumbuhan yang positif selama periode pengamatan.

2. Beberapa kategori produk mendominasi baik dari sisi jumlah pesanan maupun pendapatan sehingga menjadi kontributor utama performa bisnis.

3. Kategori unggulan dapat dijadikan prioritas dalam strategi pemasaran, manajemen stok, dan pengembangan produk.
""")

st.subheader("🎯 Recommendation")

st.write("""
- Optimalkan promosi pada periode dengan transaksi tinggi.
- Fokus pada kategori produk dengan pendapatan terbesar.
- Tingkatkan ketersediaan stok untuk kategori dengan permintaan tertinggi.
- Terapkan strategi cross-selling dan up-selling pada produk unggulan.
- Lakukan monitoring performa penjualan secara berkala melalui dashboard.
""")

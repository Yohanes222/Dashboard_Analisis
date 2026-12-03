
import os
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# 1. KONFIGURASI DASHBOARD
# ==========================================

st.set_page_config(
    page_title="Olist E-Commerce Dashboard",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }

    .block-container {
        padding-top: 2rem;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #e5e7eb;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. LOAD DATASET
# ==========================================

@st.cache_data
def load_data():

    orders = pd.read_csv(
        os.path.join(BASE_DIR, "olist_orders_dataset.csv")
    )

    order_items = pd.read_csv(
        os.path.join(BASE_DIR, "olist_order_items_dataset.csv")
    )

    products = pd.read_csv(
        os.path.join(BASE_DIR, "olist_products_dataset.csv")
    )

    translation = pd.read_csv(
        os.path.join(BASE_DIR, "product_category_name_translation.csv")
    )

    # Mengubah kolom tanggal
    orders["order_purchase_timestamp"] = pd.to_datetime(
        orders["order_purchase_timestamp"],
        errors="coerce"
    )

    # Menggabungkan dataset
    data = order_items.merge(
        orders[["order_id", "order_purchase_timestamp"]],
        on="order_id",
        how="inner"
    )

    data = data.merge(
        products[["product_id", "product_category_name"]],
        on="product_id",
        how="left"
    )

    data = data.merge(
        translation,
        on="product_category_name",
        how="left"
    )

    # Menggunakan nama kategori bahasa Inggris
    data["category"] = data[
        "product_category_name_english"
    ].fillna(
        data["product_category_name"]
    )

    data["category"] = data["category"].fillna("Unknown")

    data["price"] = pd.to_numeric(
        data["price"],
        errors="coerce"
    ).fillna(0)

    data = data.dropna(
        subset=["order_purchase_timestamp"]
    )

    return data


try:
    data = load_data()

except Exception as e:
    st.error(f"Gagal memuat dataset: {e}")
    st.stop()


# ==========================================
# 3. SIDEBAR FILTER
# ==========================================

st.sidebar.title("📊 Dashboard Filter")

st.sidebar.markdown("### Filter Tanggal")

min_date = data["order_purchase_timestamp"].min().date()
max_date = data["order_purchase_timestamp"].max().date()

date_range = st.sidebar.date_input(
    "Pilih Rentang Tanggal",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = date_range[0]
    end_date = date_range[0]

st.sidebar.markdown("---")

top_n = st.sidebar.slider(
    "Jumlah Kategori Teratas",
    min_value=3,
    max_value=10,
    value=5
)

chart_type = st.sidebar.selectbox(
    "Jenis Grafik Tren Penjualan",
    ["Line Chart", "Bar Chart"]
)

st.sidebar.markdown("---")

category_type = st.sidebar.radio(
    "Analisis Kategori Berdasarkan",
    ["Revenue", "Orders"]
)


# ==========================================
# 4. FILTER DATA BERDASARKAN TANGGAL
# ==========================================

filtered_data = data[
    (data["order_purchase_timestamp"].dt.date >= start_date) &
    (data["order_purchase_timestamp"].dt.date <= end_date)
].copy()


# ==========================================
# 5. PERHITUNGAN KPI
# ==========================================

total_revenue = filtered_data["price"].sum()

total_orders = filtered_data["order_id"].nunique()

total_products = filtered_data["product_id"].nunique()

total_categories = filtered_data["category"].nunique()


# ==========================================
# 6. PERHITUNGAN KATEGORI DINAMIS
# ==========================================

category_summary = (
    filtered_data
    .groupby("category")
    .agg(
        total_revenue=("price", "sum"),
        total_orders=("order_id", "nunique"),
        total_products=("product_id", "nunique")
    )
    .reset_index()
)

# Urutkan berdasarkan revenue
top_revenue = (
    category_summary
    .sort_values(
        by="total_revenue",
        ascending=False
    )
    .head(top_n)
)

# Urutkan berdasarkan jumlah pesanan
top_orders = (
    category_summary
    .sort_values(
        by="total_orders",
        ascending=False
    )
    .head(top_n)
)


# ==========================================
# 7. PERHITUNGAN TREN BULANAN
# ==========================================

if not filtered_data.empty:

    filtered_data["year_month"] = (
        filtered_data["order_purchase_timestamp"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_summary = (
        filtered_data
        .groupby("year_month")
        .agg(
            revenue=("price", "sum"),
            orders=("order_id", "nunique")
        )
        .reset_index()
    )

    monthly_summary = monthly_summary.sort_values(
        "year_month"
    )

else:

    monthly_summary = pd.DataFrame(
        columns=["year_month", "revenue", "orders"]
    )


# ==========================================
# 8. HEADER DASHBOARD
# ==========================================

st.title("📊 Olist E-Commerce Analytics Dashboard")

st.markdown("""
Dashboard analisis penjualan e-commerce Olist
berdasarkan data transaksi, produk, dan kategori produk.
""")

st.caption(
    f"Periode analisis: {start_date} sampai {end_date}"
)

st.markdown("---")


# ==========================================
# 9. KPI DASHBOARD
# ==========================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Revenue",
        f"R$ {total_revenue:,.2f}"
    )

with col2:
    st.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

with col3:
    st.metric(
        "Total Products",
        f"{total_products:,}"
    )

with col4:
    st.metric(
        "Total Categories",
        f"{total_categories:,}"
    )

st.markdown("---")


# ==========================================
# 10. TAB DASHBOARD
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Sales Trends",
    "📦 Product Categories",
    "🔎 Data Explorer",
    "💡 Insights"
])


# ==========================================
# TAB 1: SALES TRENDS
# ==========================================

with tab1:

    st.subheader("Sales Performance")

    if monthly_summary.empty:

        st.warning("Tidak ada transaksi pada rentang tanggal ini.")

    else:

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("#### Monthly Orders")

            fig, ax = plt.subplots(figsize=(10, 5))

            if chart_type == "Line Chart":

                sns.lineplot(
                    data=monthly_summary,
                    x="year_month",
                    y="orders",
                    marker="o",
                    ax=ax
                )

            else:

                sns.barplot(
                    data=monthly_summary,
                    x="year_month",
                    y="orders",
                    ax=ax
                )

            ax.set_xlabel("Month")
            ax.set_ylabel("Number of Orders")
            ax.tick_params(axis="x", rotation=45)

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        with col2:

            st.markdown("#### Monthly Revenue")

            fig, ax = plt.subplots(figsize=(10, 5))

            if chart_type == "Line Chart":

                sns.lineplot(
                    data=monthly_summary,
                    x="year_month",
                    y="revenue",
                    marker="o",
                    ax=ax
                )

            else:

                sns.barplot(
                    data=monthly_summary,
                    x="year_month",
                    y="revenue",
                    ax=ax
                )

            ax.set_xlabel("Month")
            ax.set_ylabel("Revenue (R$)")
            ax.tick_params(axis="x", rotation=45)

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        st.markdown("#### Monthly Sales Summary")

        st.dataframe(
            monthly_summary,
            use_container_width=True
        )


# ==========================================
# TAB 2: PRODUCT CATEGORIES
# ==========================================

with tab2:

    st.subheader("Product Category Analysis")

    if category_summary.empty:

        st.warning("Tidak ada data kategori pada periode ini.")

    else:

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("#### Top Categories by Revenue")

            fig, ax = plt.subplots(figsize=(10, 6))

            sns.barplot(
                data=top_revenue,
                x="total_revenue",
                y="category",
                ax=ax
            )

            ax.set_xlabel("Revenue (R$)")
            ax.set_ylabel("Category")
            ax.set_title("Top Categories by Revenue")

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        with col2:

            st.markdown("#### Top Categories by Orders")

            fig, ax = plt.subplots(figsize=(10, 6))

            sns.barplot(
                data=top_orders,
                x="total_orders",
                y="category",
                ax=ax
            )

            ax.set_xlabel("Number of Orders")
            ax.set_ylabel("Category")
            ax.set_title("Top Categories by Orders")

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        st.markdown("---")

        st.markdown("#### Category Detail")

        if category_type == "Revenue":

            selected_category = top_revenue.sort_values(
                "total_revenue",
                ascending=False
            )

        else:

            selected_category = top_orders.sort_values(
                "total_orders",
                ascending=False
            )

        st.dataframe(
            selected_category,
            use_container_width=True
        )


# ==========================================
# TAB 3: DATA EXPLORER
# ==========================================

with tab3:

    st.subheader("Data Explorer")

    explorer_type = st.selectbox(
        "Pilih Data yang Ingin Ditampilkan",
        [
            "Transaction Details",
            "Monthly Summary",
            "Category Summary"
        ]
    )

    if explorer_type == "Transaction Details":

        st.dataframe(
            filtered_data[
                [
                    "order_id",
                    "product_id",
                    "category",
                    "price",
                    "order_purchase_timestamp"
                ]
            ],
            use_container_width=True
        )

    elif explorer_type == "Monthly Summary":

        st.dataframe(
            monthly_summary,
            use_container_width=True
        )

    else:

        st.dataframe(
            category_summary.sort_values(
                "total_revenue",
                ascending=False
            ),
            use_container_width=True
        )

    st.caption(
        f"Jumlah baris transaksi: {len(filtered_data):,}"
    )


# ==========================================
# TAB 4: INSIGHTS
# ==========================================

with tab4:

    st.subheader("Business Insights")

    if filtered_data.empty:

        st.warning(
            "Belum ada data untuk menghasilkan insight "
            "pada rentang tanggal yang dipilih."
        )

    else:

        # Bulan dengan revenue tertinggi
        highest_month = monthly_summary.loc[
            monthly_summary["revenue"].idxmax()
        ]

        # Kategori revenue tertinggi
        best_revenue_category = category_summary.loc[
            category_summary["total_revenue"].idxmax()
        ]

        # Kategori order tertinggi
        best_order_category = category_summary.loc[
            category_summary["total_orders"].idxmax()
        ]

        st.markdown("### 📅 Best Sales Month")

        st.write(
            f"Bulan dengan pendapatan tertinggi adalah "
            f"**{highest_month['year_month']}** dengan revenue "
            f"sebesar **R$ {highest_month['revenue']:,.2f}**."
        )

        st.markdown("### 🏆 Best Revenue Category")

        st.write(
            f"Kategori dengan pendapatan tertinggi adalah "
            f"**{best_revenue_category['category']}** "
            f"dengan total revenue "
            f"**R$ {best_revenue_category['total_revenue']:,.2f}**."
        )

        st.markdown("### 📦 Most Ordered Category")

        st.write(
            f"Kategori dengan jumlah pesanan tertinggi adalah "
            f"**{best_order_category['category']}** "
            f"dengan **{best_order_category['total_orders']:,} pesanan**."
        )

        st.markdown("### 📊 General Performance")

        st.write(
            f"Pada periode yang dipilih terdapat "
            f"**{total_orders:,} pesanan**, "
            f"menghasilkan revenue sebesar "
            f"**R$ {total_revenue:,.2f}**, "
            f"dan mencakup **{total_categories:,} kategori produk**."
        )


# ==========================================
# 11. FOOTER
# ==========================================

st.markdown("---")

st.caption(
    "Olist E-Commerce Analytics Dashboard | "
    "Data Source: Brazilian E-Commerce Public Dataset by Olist"
)

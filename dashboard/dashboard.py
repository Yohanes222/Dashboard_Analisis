
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# ==================================================
# KONFIGURASI HALAMAN
# ==================================================

st.set_page_config(
    page_title="E-Commerce Analysis Dashboard",
    page_icon="🛒",
    layout="wide"
)

# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>
    .main {
        background-color: #f8fafc;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    h1, h2, h3 {
        color: #1e293b;
    }

    [data-testid="stSidebar"] {
        background-color: #f1f5f9;
    }
</style>
""", unsafe_allow_html=True)

# ==================================================
# LOAD DATA
# ==================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_data():
    monthly = pd.read_csv(
        os.path.join(BASE_DIR, "monthly_summary.csv")
    )

    revenue = pd.read_csv(
        os.path.join(BASE_DIR, "top_revenue_categories.csv")
    )

    orders = pd.read_csv(
        os.path.join(BASE_DIR, "top_order_categories.csv")
    )

    monthly["month_date"] = pd.to_datetime(
        monthly["year_month"].astype(str),
        errors="coerce"
    )

    return monthly, revenue, orders


try:
    monthly_summary, top_revenue, top_orders = load_data()

except Exception as e:
    st.error(f"Gagal memuat dataset: {e}")
    st.stop()


# ==================================================
# HEADER
# ==================================================

st.title("🛒 E-Commerce Analytics Dashboard")

st.markdown("""
Dashboard interaktif untuk menganalisis performa penjualan,
tren pendapatan, dan kategori produk pada E-Commerce Public Dataset.
""")

st.divider()


# ==================================================
# SIDEBAR FILTER
# ==================================================

st.sidebar.title("⚙️ Dashboard Filters")

st.sidebar.markdown("Atur tampilan analisis berdasarkan kebutuhan.")

# Filter tanggal
valid_dates = monthly_summary["month_date"].dropna()

if valid_dates.empty:
    st.error("Kolom year_month tidak memiliki tanggal yang valid.")
    st.stop()

min_date = valid_dates.min().date()
max_date = valid_dates.max().date()

date_range = st.sidebar.date_input(
    "Pilih Rentang Bulan",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Filter jumlah kategori
top_n = st.sidebar.slider(
    "Jumlah Top Kategori",
    min_value=3,
    max_value=10,
    value=10
)

# Filter jenis grafik
chart_type = st.sidebar.selectbox(
    "Jenis Visualisasi",
    ["Line Chart", "Bar Chart"]
)

# Filter kategori
category_type = st.sidebar.radio(
    "Analisis Kategori",
    ["Revenue", "Orders"]
)

st.sidebar.divider()

st.sidebar.info(
    "Dashboard E-Commerce Analysis\n\n"
    "Data Visualization & Exploratory Data Analysis"
)


# ==================================================
# FILTER DATA
# ==================================================

if len(date_range) == 2:

    start_date, end_date = date_range

    filtered_monthly = monthly_summary[
        (monthly_summary["month_date"].dt.date >= start_date) &
        (monthly_summary["month_date"].dt.date <= end_date)
    ].copy()

else:
    filtered_monthly = monthly_summary.copy()


filtered_revenue = top_revenue.head(top_n).copy()
filtered_orders = top_orders.head(top_n).copy()


# ==================================================
# KPI
# ==================================================

st.subheader("📊 Business Overview")

total_orders = filtered_monthly["total_orders"].sum()
total_revenue = filtered_monthly["total_revenue"].sum()

if not filtered_revenue.empty:
    top_category_revenue = filtered_revenue.iloc[0][
        "product_category_name_english"
    ]
else:
    top_category_revenue = "-"

if not filtered_orders.empty:
    top_category_orders = filtered_orders.iloc[0][
        "product_category_name_english"
    ]
else:
    top_category_orders = "-"

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Orders",
        f"{total_orders:,.0f}"
    )

with col2:
    st.metric(
        "Total Revenue",
        f"R$ {total_revenue:,.2f}"
    )

with col3:
    st.metric(
        "Top Revenue Category",
        top_category_revenue
    )

with col4:
    st.metric(
        "Top Order Category",
        top_category_orders
    )

st.caption(
    f"Periode analisis: {start_date if len(date_range) == 2 else min_date} "
    f"sampai {end_date if len(date_range) == 2 else max_date}"
    if len(date_range) == 2 else "Menampilkan seluruh periode."
)

st.divider()


# ==================================================
# TABS
# ==================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Sales Trends",
    "🏆 Product Categories",
    "📋 Data Explorer",
    "💡 Insights"
])


# ==================================================
# TAB 1 - SALES TRENDS
# ==================================================

with tab1:

    st.subheader("Monthly Sales Performance")

    if filtered_monthly.empty:

        st.warning("Tidak ada data pada periode yang dipilih.")

    else:

        col1, col2 = st.columns(2)

        # Orders Chart
        with col1:

            st.markdown("#### 📦 Monthly Orders")

            fig, ax = plt.subplots(figsize=(10, 5))

            if chart_type == "Line Chart":

                sns.lineplot(
                    data=filtered_monthly,
                    x="year_month",
                    y="total_orders",
                    marker="o",
                    ax=ax
                )

            else:

                sns.barplot(
                    data=filtered_monthly,
                    x="year_month",
                    y="total_orders",
                    ax=ax
                )

            ax.set_xlabel("Month")
            ax.set_ylabel("Total Orders")
            ax.tick_params(axis="x", rotation=45)
            ax.grid(axis="y", alpha=0.2)

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        # Revenue Chart
        with col2:

            st.markdown("#### 💰 Monthly Revenue")

            fig, ax = plt.subplots(figsize=(10, 5))

            if chart_type == "Line Chart":

                sns.lineplot(
                    data=filtered_monthly,
                    x="year_month",
                    y="total_revenue",
                    marker="o",
                    color="green",
                    ax=ax
                )

            else:

                sns.barplot(
                    data=filtered_monthly,
                    x="year_month",
                    y="total_revenue",
                    color="green",
                    ax=ax
                )

            ax.set_xlabel("Month")
            ax.set_ylabel("Revenue (BRL)")
            ax.tick_params(axis="x", rotation=45)
            ax.grid(axis="y", alpha=0.2)

            plt.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        st.markdown("#### 📊 Monthly Sales Data")

        st.dataframe(
            filtered_monthly.drop(columns=["month_date"]),
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# TAB 2 - PRODUCT CATEGORIES
# ==================================================

with tab2:

    st.subheader("Product Category Performance")

    col1, col2 = st.columns(2)

    # Revenue Category
    with col1:

        st.markdown("#### 🏆 Top Categories by Revenue")

        fig, ax = plt.subplots(figsize=(9, 6))

        sns.barplot(
            data=filtered_revenue,
            x="total_revenue",
            y="product_category_name_english",
            color="steelblue",
            ax=ax
        )

        ax.set_xlabel("Revenue (BRL)")
        ax.set_ylabel("Category")
        ax.grid(axis="x", alpha=0.2)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Orders Category
    with col2:

        st.markdown("#### 📦 Top Categories by Orders")

        fig, ax = plt.subplots(figsize=(9, 6))

        sns.barplot(
            data=filtered_orders,
            x="total_orders",
            y="product_category_name_english",
            color="seagreen",
            ax=ax
        )

        ax.set_xlabel("Total Orders")
        ax.set_ylabel("Category")
        ax.grid(axis="x", alpha=0.2)

        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    st.divider()

    # Category selection
    st.markdown("#### 🔎 Category Detail")

    if category_type == "Revenue":

        category_data = filtered_revenue
        selected_column = "total_revenue"

    else:

        category_data = filtered_orders
        selected_column = "total_orders"

    if not category_data.empty:

        selected_category = st.selectbox(
            "Pilih Kategori Produk",
            category_data["product_category_name_english"].tolist()
        )

        selected_data = category_data[
            category_data["product_category_name_english"]
            == selected_category
        ]

        value = selected_data.iloc[0][selected_column]

        if category_type == "Revenue":

            st.metric(
                f"Revenue - {selected_category}",
                f"R$ {value:,.2f}"
            )

        else:

            st.metric(
                f"Orders - {selected_category}",
                f"{value:,.0f}"
            )


# ==================================================
# TAB 3 - DATA EXPLORER
# ==================================================

with tab3:

    st.subheader("📋 Explore Dataset")

    dataset_choice = st.selectbox(
        "Pilih Dataset",
        [
            "Monthly Summary",
            "Top Revenue Categories",
            "Top Order Categories"
        ]
    )

    if dataset_choice == "Monthly Summary":

        display_data = filtered_monthly.drop(
            columns=["month_date"]
        )

    elif dataset_choice == "Top Revenue Categories":

        display_data = filtered_revenue

    else:

        display_data = filtered_orders

    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="⬇️ Download CSV",
        data=display_data.to_csv(index=False).encode("utf-8"),
        file_name=f"{dataset_choice.lower().replace(' ', '_')}.csv",
        mime="text/csv"
    )

    st.caption(
        f"Total data ditampilkan: {len(display_data):,} baris"
    )


# ==================================================
# TAB 4 - INSIGHTS
# ==================================================

with tab4:

    st.subheader("💡 Business Insights")

    if not filtered_monthly.empty:

        highest_orders = filtered_monthly.loc[
            filtered_monthly["total_orders"].idxmax()
        ]

        highest_revenue = filtered_monthly.loc[
            filtered_monthly["total_revenue"].idxmax()
        ]

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("#### 📦 Highest Orders")

            st.success(
                f"Bulan dengan jumlah pesanan tertinggi adalah "
                f"**{highest_orders['year_month']}** dengan "
                f"**{highest_orders['total_orders']:,.0f} pesanan**."
            )

        with col2:

            st.markdown("#### 💰 Highest Revenue")

            st.success(
                f"Bulan dengan pendapatan tertinggi adalah "
                f"**{highest_revenue['year_month']}** dengan "
                f"**R$ {highest_revenue['total_revenue']:,.2f}**."
            )

    st.divider()

    st.markdown("#### 🏆 Category Insights")

    st.write(
        f"Kategori dengan revenue tertinggi: **{top_category_revenue}**."
    )

    st.write(
        f"Kategori dengan jumlah pesanan tertinggi: "
        f"**{top_category_orders}**."
    )

    st.divider()

    st.markdown("#### 🎯 Business Recommendations")

    st.write("""
    1. Optimalkan promosi pada periode dengan transaksi tinggi.
    2. Fokus pada kategori produk dengan pendapatan terbesar.
    3. Tingkatkan ketersediaan stok untuk kategori dengan permintaan tertinggi.
    4. Terapkan strategi cross-selling dan up-selling pada produk unggulan.
    5. Lakukan monitoring performa penjualan secara berkala.
    """)


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "E-Commerce Analytics Dashboard | "
    "Data Analysis & Visualization"
)

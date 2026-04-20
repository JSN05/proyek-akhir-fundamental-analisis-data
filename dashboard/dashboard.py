import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load Dataset
df = pd.read_csv('dashboard/main_data.csv')

# Mengubah object ke datetime (cleaning data)
df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
df['order_delivered_customer_date'] = pd.to_datetime(df['order_delivered_customer_date'])

# Revenue
df['revenue'] = df['price']

# Judul Dashboard Streamlit
st.title("Dashboard E-Commerce")

# Filter Sidebar untuk dashboard
state_list = df['customer_state'].unique().tolist()
state_list.sort()
state_list.insert(0, "All State")

selected_state = st.sidebar.selectbox(
    "Pilih State",
    options=state_list
)

if selected_state == "All State":
    df_filtered = df.copy()
else:
    df_filtered = df[df['customer_state'] == selected_state].copy()

# KPI Dashboard
st.subheader("Key Metrics")

total_revenue = df_filtered['price'].sum()
total_orders = df_filtered['order_id'].nunique()

col1, col2 = st.columns(2)
col1.metric("Total Revenue", f"${total_revenue:,.2f}")
col2.metric("Total Orders", total_orders)

# Visualisasi Top 10 Kategori produk terlaris
st.subheader("Top 10 Kategori Produk Berdasarkan Revenue")

top_category = (
    df_filtered.groupby('product_category_name')['revenue']
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

fig, ax = plt.subplots()
top_category.sort_values().plot(kind='barh', ax=ax)
ax.set_xlabel('Total Revenue')
ax.set_ylabel('Kategori Produk')
st.pyplot(fig)

# Visualisasi analisa Tren Penjualan
st.subheader("Tren Revenue Bulanan")

df_filtered['order_month'] = df_filtered['order_purchase_timestamp'].dt.to_period('M')

monthly = df_filtered.groupby('order_month')['revenue'].sum()
monthly.index = monthly.index.astype(str)

fig, ax = plt.subplots()
monthly.plot(ax=ax)
ax.set_xlabel('Bulan')
ax.set_ylabel('Revenue')
st.pyplot(fig)

# Visualisasi hubungan antara waktu pengiriman dan rating customer
st.subheader("Pengaruh Waktu Pengiriman dengan Rating")

# Menghitung Delivery time
df_filtered['delivery_time'] = (
    df_filtered['order_delivered_customer_date'] -
    df_filtered['order_purchase_timestamp']
).dt.days

# Data Cleaning
df_delivery = df_filtered.dropna(subset=['delivery_time', 'review_score'])
df_delivery = df_delivery[df_delivery['delivery_time'] < 120]

# Menampilkan Visualisasi
fig, ax = plt.subplots()

sns.regplot(
    x='delivery_time',
    y='review_score',
    data=df_delivery,
    scatter_kws={'alpha':0.3},
    line_kws={'color':'red'},
    ax=ax
)

ax.set_title("Hubungan Waktu Pengiriman dengan Rating")
ax.set_xlabel("Waktu Pengiriman (Hari)")
ax.set_ylabel("Review Score")
ax.set_ylim(1, 5)

st.pyplot(fig)
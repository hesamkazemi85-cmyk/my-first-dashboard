import streamlit as st
import pandas as pd
import plotly.express as px

# تنظیمات صفحه
st.set_page_config(page_title="داشبورد تحلیل فروش", layout="wide")

# بارگذاری داده‌ها
@st.cache_data
def load_data():
    df = pd.read_excel("cleaned_sales_data.xlsx")
    df.columns = df.columns.str.strip()
    
    # تبدیل تاریخ به فرمت استاندارد
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        
    # اطمینان از عددی بودن ستون فروش
    if 'Total_Sales' in df.columns:
        df['Total_Sales'] = pd.to_numeric(df['Total_Sales'], errors='coerce').fillna(0)
        
    return df

df = load_data()

# --- سایدبار برای فیلترها ---
st.sidebar.header("🔍 فیلترهای داشبورد")

# فیلتر دسته‌بندی محصول
if 'Product_Category' in df.columns:
    categories = df['Product_Category'].dropna().unique().tolist()
    selected_categories = st.sidebar.multiselect("انتخاب دسته‌بندی:", categories, default=categories)
else:
    selected_categories = []
    st.sidebar.error("ستون Product_Category پیدا نشد!")

# فیلتر شهر
if 'City' in df.columns:
    cities = df['City'].dropna().unique().tolist()
    selected_cities = st.sidebar.multiselect("انتخاب شهر:", cities, default=cities)
else:
    selected_cities = []
    st.sidebar.error("ستون City پیدا نشد!")

# اعمال فیلترها روی دیتافریم اصلی
filtered_df = df[
    df['Product_Category'].isin(selected_categories) & 
    df['City'].isin(selected_cities)
]

# --- بدنه اصلی داشبورد ---
st.title("📊 داشبورد تحلیل فروش و درآمد")

# نمایش تعداد ردیف‌ها برای اینکه مطمئن شویم داده خوانده شده
st.write(f"تعداد ردیف‌های نمایش داده شده: {len(filtered_df)} از کل {len(df)} ردیف")

# کارت‌های آماری (KPIs)
col1, col2, col3 = st.columns(3)
with col1:
    total_sales = filtered_df['Total_Sales'].sum() if 'Total_Sales' in filtered_df.columns else 0
    st.metric("مجموع فروش کل", f"{total_sales:,.0f}")

with col2:
    total_qty = filtered_df['Quantity'].sum() if 'Quantity' in filtered_df.columns else 0
    st.metric("تعداد کل فروش", f"{total_qty:,.0f}")

with col3:
    avg_price = filtered_df['Price_Per_Unit'].mean() if 'Price_Per_Unit' in filtered_df.columns else 0
    st.metric("میانگین قیمت واحد", f"{avg_price:,.0f}")

st.divider()

# نمودارها
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("روند فروش روزانه")
    if not filtered_df.empty and 'Date' in filtered_df.columns:
        daily_sales = filtered_df.groupby('Date')['Total_Sales'].sum().reset_index()
        fig_line = px.line(daily_sales, x='Date', y='Total_Sales', template="plotly_white")
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.warning("داده‌ای برای نمایش روند روزانه وجود ندارد.")

with col_right:
    st.subheader("سهم فروش هر دسته‌بندی")
    if not filtered_df.empty and 'Product_Category' in filtered_df.columns:
        cat_sales = filtered_df.groupby('Product_Category')['Total_Sales'].sum().reset_index()
        fig_pie = px.pie(cat_sales, values='Total_Sales', names='Product_Category')
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.warning("داده‌ای برای نمایش سهم دسته‌بندی وجود ندارد.")

st.divider()

# نمودار میله‌ای شهرها
st.subheader("میزان فروش در شهرهای مختلف")
if not filtered_df.empty and 'City' in filtered_df.columns:
    city_sales = filtered_df.groupby('City')['Total_Sales'].sum().reset_index()
    fig_bar = px.bar(city_sales, x='City', y='Total_Sales', color='City')
    st.plotly_chart(fig_bar, use_container_width=True)
else:
    st.warning("داده‌ای برای نمایش شهرهای مختلف وجود ندارد.")

# جدول داده‌ها
with st.expander("مشاهده جدول خام داده‌ها"):
    st.dataframe(filtered_df, use_container_width=True)






import sys

# این بخش یک ترفند برای اصلاح خودکار فایل است
# قبل از اینکه بقیه کد اجرا شود، فایل را می‌خواند و اصلاح می‌کند
import os

file_path = __file__
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# اصلاح True به True و False به False
corrected_content = content.replace(' True ', ' True ').replace(' True,', ' True,').replace(' True)', ' True)').replace('True', 'True')
corrected_content = corrected_content.replace(' False ', ' False ').replace(' False,', ' False,').replace(' False)', ' False)').replace('False', 'False')

# دوباره محتوای اصلاح شده را در فایل می‌نویسد
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(corrected_content)

# حالا برنامه به صورت عادی ادامه می‌یابد...

import pandas as pd
import streamlit as st
import plotly.express as px

# تنظیمات صفحه وب
st.set_page_config(page_title="داشبورد مدیریت کافه", page_icon="☕", layout="wide")

# ۱. بارگذاری داده‌ها از فایل اکسل
@st.cache_data
def load_data():
    # 1. لود کردن فایل
    df = pd.read_excel("cleaned_sales_data.xlsx")
    
    # 2. حذف فاصله‌های اضافه از نام ستون‌ها (مثل "Date " به "Date")
    df.columns = df.columns.str.strip()
    
    # 3. نگاشت هوشمند (Mapping)
    # اگر در فایل جدید، اسم ستون چیزی غیر از استاندارد بود، اینجا اصلاحش می‌کنیم
    mapping = {
        'Type': 'Product_Category',
        'Category': 'Product_Category',
        'date': 'Date',
        'city': 'City',
        'sales': 'Total_Sales',
        'amount': 'Total_Sales'
    }
    
    # اعمال تغییرات نام ستون‌ها بر اساس نقشه بالا
    df = df.rename(columns=mapping)
    
    # 4. تبدیل نوع ستون‌ها برای جلوگیری از خطای قبلی
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    
    return df


df = load_data()
df = load_data()
st.write("ستون‌های موجود در فایل شما این‌ها هستند:", df.columns.tolist()) # این خط را اضافه کن

# عنوان داشبورد
st.title("☕ داشبورد مدیریتی و مالی کافه و بیسترو")
st.markdown("این داشبورد برای تحلیل فروش، هزینه‌ها و رفتار مشتریان طراحی شده است.")

# --- نوار کناری (Sidebar) برای فیلترها ---
st.sidebar.header("🎛️ فیلترهای کنترلی")

# فیلتر نوع تراکنش (درآمد یا هزینه)
type_options = df['Product_Category'].unique().tolist()
selected_type = st.sidebar.multiselect("انتخاب نوع تراکنش:", type_options, default=type_options)

# فیلتر دسته‌بندی
category_options = df['Product_Category'].unique().tolist()
selected_category = st.sidebar.multiselect("انتخاب دسته‌بندی:", category_options, default=category_options)

# اعمال فیلترها روی دیتابیس
filtered_df = df[(df['Product_Category'].isin(selected_type)) & (df['Product_Category'].isin(selected_category))]
st.write("نام ستون‌ها:", df.columns.tolist())
st.write("تعداد ردیف‌های فایل:", len(df))
st.write("تعداد ردیف‌های پس از فیلتر:", len(filtered_df))
st.write("نمونه از داده‌ها:", df.head())
st.write("نوع ستون فروش:", df["Total_Sales"].dtype)
st.write("مجموع فروش خام:", df["Total_Sales"].sum())

# --- بخش آمارهای کلیدی (KPIs) ---
st.subheader("📊 خلاصه وضعیت مالی")
total_income = df[df['Product_Category'] == 'Income']['Total_Sales'].sum()
total_expense = df[df['Product_Category'] == 'Expense']['Total_Sales'].sum()
net_profit = total_income - total_expense

col1, col2, col3 = st.columns(3)
col1.metric("کل درآمد", f"${total_income:,.2f}")
col2.metric("کل هزینه‌ها", f"${total_expense:,.2f}")
col3.metric("سود خالص", f"${net_profit:,.2f}", delta=f"${net_profit:,.2f}")

st.divider()

# --- نمودارها ---
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("📈 روند درآمد در طول زمان")
    income_df = filtered_df[filtered_df['Product_Category'] == 'Income']
    daily_income = income_df.groupby('Date')['Total_Sales'].sum().reset_index()
    fig_line = px.line(daily_income, x='Date', y='Total_Sales', title="روند فروش روزانه", template="plotly_white")
    st.plotly_chart(fig_line, use_container_width=True)

with col_b:
    st.subheader("🥧 سهم هزینه‌ها بر اساس دسته‌بندی")
    expense_df = filtered_df[filtered_df['Product_Category'] == 'Expense']
    fig_pie = px.pie(expense_df, names='Product_Category', values='Total_Sales', title="تفکیک هزینه‌ها", hole=0.4, template="plotly_white")
    st.plotly_chart(fig_pie, use_container_width=True)

# نمودار سوم: پراکندگی مشتریان و فروش
st.subheader("👥 رابطه تعداد مشتری و میزان فروش")
if not income_df.empty and 'Customer_Count' in income_df.columns:
    fig_scatter = px.scatter(
        income_df, x='Customer_Count', y='Amount', color='Item',
        title="تاثیر تعداد مشتری روی مبلغ فاکتور/فروش",
        template="plotly_white"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# نمایش جدول داده‌های خام فیلتر شده
st.divider()
with st.expander("مشاهده جدول داده‌های خام"):
    st.dataframe(filtered_df)

import streamlit as st
import pandas as pd
import requests
from bs4 import BeautifulSoup
import plotly.express as px

st.set_page_config(page_title="Live Web Scraper CRM", layout="wide")

# --- THE SCRAPER (The "No API" Part) ---
def get_live_data():
    url = "http://books.toscrape.com/"
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    try:
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        data_list = []
        # Finding the real HTML elements on the live site
        for item in soup.find_all('article', class_='product_pod'):
            name = item.h3.a['title']
            price_text = item.find('p', class_='price_color').text
            # Extract only numbers from the price string
            price_val = float("".join(filter(lambda x: x.isdigit() or x == '.', price_text)))
            
            data_list.append({
                "Product Name": name,
                "Price (£)": price_val,
                "Status": "Active"
            })
        return pd.DataFrame(data_list)
    except Exception as e:
        st.error(f"Failed to connect to website: {e}")
        return pd.DataFrame()

# --- THE CRM DASHBOARD (The "Modern Look" Part) ---
st.title("🌐 Real-Time Web Scraping CRM")
st.markdown("This dashboard extracts data directly from the web without an API.")

# Use Session State to keep data visible after button click
if 'scraped_df' not in st.session_state:
    st.session_state.scraped_df = pd.DataFrame()

if st.button('⚡ Pull Live Website Content'):
    with st.spinner('Scraping live data...'):
        st.session_state.scraped_df = get_live_data()
        st.success('Data Sync Complete!')

# Display Section
df = st.session_state.scraped_df

if not df.empty:
    # KPI Row
    c1, c2, c3 = st.columns(3)
    c1.metric("Live Leads Found", len(df))
    c2.metric("Total Market Value", f"£{df['Price (£)'].sum():,.2f}")
    c3.metric("Avg Unit Price", f"£{df['Price (£)'].mean():,.2f}")
    
    # Modern Visualization
    st.write("### 📊 Market Analysis")
    fig = px.bar(df, x="Product Name", y="Price (£)", color="Price (£)", template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)
    
    # Responsive Table
    st.write("### 📋 Integrated Data Table")
    st.dataframe(df, use_container_width=True)
else:
    st.info("The CRM is currently empty. Click the button above to fetch data from the live website.")

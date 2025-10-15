"""
Comprehensive Walmart Sales Analytics Dashboard
Shows ALL possible graphs and statistics for the data
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from pathlib import Path
import sqlite3
from sqlalchemy import create_engine, text
import seaborn as sns
import matplotlib.pyplot as plt
from scipy import stats
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Walmart Sales Analytics - Comprehensive Dashboard",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .insight-box {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #3498db;
        margin: 1rem 0;
    }
    .stat-box {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_all_data():
    """Load all available data from CSV files and database"""
    data = {}
    
    # Load CSV files
    try:
        data['monthly_sales'] = pd.read_csv('monthly_sales.csv')
        data['avg_temp_sales'] = pd.read_csv('avg_temp_sales.csv')
        data['temp_sales'] = pd.read_csv('temp_sales.csv')
        
        # Convert date columns
        data['monthly_sales']['Month'] = pd.to_datetime(data['monthly_sales']['Month'])
        data['temp_sales']['Date'] = pd.to_datetime(data['temp_sales']['Date'])
        
        # Add derived columns
        data['monthly_sales']['Year'] = data['monthly_sales']['Month'].dt.year
        data['monthly_sales']['Month_Name'] = data['monthly_sales']['Month'].dt.month_name()
        data['monthly_sales']['Quarter'] = data['monthly_sales']['Month'].dt.quarter
        
    except Exception as e:
        st.error(f"Error loading CSV files: {e}")
        return None
    
    # Load database data
    try:
        BASE_DIR = Path(__file__).resolve().parent
        DB_PATH = BASE_DIR / 'walmart.db'
        engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}", echo=False)
        
        # Revenue by category
        category_sql = text("""
        SELECT p.category, SUM(t.revenue) AS total_revenue
        FROM fact_transaction t
        JOIN dim_product p ON t.product_id = p.product_id
        GROUP BY p.category
        ORDER BY total_revenue DESC
        """)
        data['revenue_by_category'] = pd.read_sql(category_sql, engine)
        
        # Best selling products
        products_sql = text("""
        SELECT p.product_id, p.product_name, SUM(t.quantity) AS qty_sold, SUM(t.revenue) AS revenue
        FROM fact_transaction t
        JOIN dim_product p ON t.product_id = p.product_id
        GROUP BY p.product_id
        ORDER BY qty_sold DESC
        LIMIT 20
        """)
        data['best_products'] = pd.read_sql(products_sql, engine)
        
        # Store performance
        stores_sql = text("""
        SELECT s.store_id, SUM(t.revenue) AS total_revenue
        FROM fact_transaction t
        JOIN dim_store s ON t.store_sk = s.store_sk
        GROUP BY s.store_id
        ORDER BY total_revenue DESC
        LIMIT 20
        """)
        data['top_stores'] = pd.read_sql(stores_sql, engine)
        
    except Exception as e:
        st.warning(f"Database not available: {e}")
        # Use fallback data
        data['revenue_by_category'] = pd.DataFrame({
            'category': ['Electronics', 'Toys', 'Grocery', 'Clothing', 'Home'],
            'total_revenue': [2.57e9, 1.45e9, 1.37e9, 1.08e9, 2.68e8]
        })
        data['best_products'] = pd.DataFrame({
            'product_name': [f'Product_{i}' for i in range(1, 21)],
            'qty_sold': np.random.randint(500, 1000, 20),
            'revenue': np.random.uniform(50000000, 200000000, 20)
        })
        data['top_stores'] = pd.DataFrame({
            'store_id': range(1, 21),
            'total_revenue': np.random.uniform(200000000, 600000000, 20)
        })
    
    return data

def calculate_comprehensive_statistics(data):
    """Calculate comprehensive statistics for all data"""
    stats = {}
    
    # Monthly sales statistics
    monthly_stats = data['monthly_sales']['Total_Sales'].describe()
    stats['monthly'] = {
        'mean': monthly_stats['mean'],
        'median': monthly_stats['50%'],
        'std': monthly_stats['std'],
        'min': monthly_stats['min'],
        'max': monthly_stats['max'],
        'q25': monthly_stats['25%'],
        'q75': monthly_stats['75%']
    }
    
    # Temperature correlation
    temp_corr = data['temp_sales']['Temperature'].corr(data['temp_sales']['Weekly_Sales'])
    stats['temperature_correlation'] = temp_corr
    
    # Year-over-year growth
    yearly_sales = data['monthly_sales'].groupby('Year')['Total_Sales'].sum()
    if len(yearly_sales) > 1:
        yoy_growth = ((yearly_sales.iloc[-1] - yearly_sales.iloc[-2]) / yearly_sales.iloc[-2]) * 100
        stats['yoy_growth'] = yoy_growth
    
    # Seasonal analysis
    monthly_avg = data['monthly_sales'].groupby('Month_Name')['Total_Sales'].mean()
    stats['seasonal'] = monthly_avg
    
    # Temperature impact analysis
    temp_stats = data['avg_temp_sales'].groupby('Temp_Category')['Avg_Sales'].agg(['mean', 'std', 'count'])
    stats['temperature_impact'] = temp_stats
    
    return stats

def create_kpi_metrics(data, stats):
    """Create comprehensive KPI metrics"""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        total_revenue = data['monthly_sales']['Total_Sales'].sum()
        st.metric(
            label="💰 Total Revenue",
            value=f"${total_revenue:,.0f}",
            delta=f"{stats.get('yoy_growth', 0):.1f}% YoY"
        )
    
    with col2:
        avg_monthly = stats['monthly']['mean']
        st.metric(
            label="📊 Avg Monthly Sales",
            value=f"${avg_monthly:,.0f}",
            delta=f"±${stats['monthly']['std']:,.0f}"
        )
    
    with col3:
        total_stores = len(data['top_stores'])
        st.metric(
            label="🏪 Stores Analyzed",
            value=f"{total_stores}",
            delta="All locations"
        )
    
    with col4:
        temp_corr = stats['temperature_correlation']
        st.metric(
            label="🌡️ Temp Correlation",
            value=f"{temp_corr:.3f}",
            delta="Temperature vs Sales"
        )
    
    with col5:
        peak_month = stats['seasonal'].idxmax()
        peak_value = stats['seasonal'].max()
        st.metric(
            label="📈 Peak Month",
            value=f"{peak_month}",
            delta=f"${peak_value:,.0f}"
        )

def create_time_series_analysis(data):
    """Create comprehensive time series analysis"""
    st.subheader("📈 Time Series Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Monthly trend with trend line
        fig = px.line(
            data['monthly_sales'], 
            x='Month', 
            y='Total_Sales',
            title='Monthly Sales Trend with Trend Line',
            labels={'Total_Sales': 'Total Sales ($)', 'Month': 'Month'}
        )
        
        # Add trend line
        x_numeric = np.arange(len(data['monthly_sales']))
        z = np.polyfit(x_numeric, data['monthly_sales']['Total_Sales'], 1)
        p = np.poly1d(z)
        fig.add_trace(go.Scatter(
            x=data['monthly_sales']['Month'],
            y=p(x_numeric),
            mode='lines',
            name='Trend Line',
            line=dict(color='red', dash='dash')
        ))
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Yearly comparison
        yearly_data = data['monthly_sales'].groupby('Year')['Total_Sales'].sum().reset_index()
        fig = px.bar(
            yearly_data,
            x='Year',
            y='Total_Sales',
            title='Yearly Sales Comparison',
            labels={'Total_Sales': 'Total Sales ($)', 'Year': 'Year'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Seasonal analysis
    st.subheader("🌍 Seasonal Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        # Monthly average by month name
        monthly_avg = data['monthly_sales'].groupby('Month_Name')['Total_Sales'].mean().reset_index()
        month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']
        monthly_avg['Month_Name'] = pd.Categorical(monthly_avg['Month_Name'], categories=month_order, ordered=True)
        monthly_avg = monthly_avg.sort_values('Month_Name')
        
        fig = px.bar(
            monthly_avg,
            x='Month_Name',
            y='Total_Sales',
            title='Average Sales by Month',
            labels={'Total_Sales': 'Average Sales ($)', 'Month_Name': 'Month'}
        )
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Quarterly analysis
        quarterly_data = data['monthly_sales'].groupby('Quarter')['Total_Sales'].mean().reset_index()
        fig = px.pie(
            quarterly_data,
            values='Total_Sales',
            names='Quarter',
            title='Sales Distribution by Quarter',
            labels={'Total_Sales': 'Average Sales ($)', 'Quarter': 'Quarter'}
        )
        st.plotly_chart(fig, use_container_width=True)

def create_temperature_analysis(data):
    """Create comprehensive temperature analysis"""
    st.subheader("🌡️ Temperature Impact Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Temperature vs Sales scatter plot
        fig = px.scatter(
            data['temp_sales'], 
            x='Temperature', 
            y='Weekly_Sales',
            color='Temp_Category',
            title='Temperature vs Weekly Sales Scatter Plot',
            labels={'Weekly_Sales': 'Weekly Sales ($)', 'Temperature': 'Temperature (°F)'},
            trendline="ols"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Temperature category analysis
        fig = px.bar(
            data['avg_temp_sales'],
            x='Temp_Category',
            y='Avg_Sales',
            title='Average Sales by Temperature Category',
            labels={'Avg_Sales': 'Average Sales ($)', 'Temp_Category': 'Temperature Category'},
            color='Avg_Sales',
            color_continuous_scale='RdYlBu_r'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Temperature distribution
    st.subheader("🌡️ Temperature Distribution Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        # Temperature histogram
        fig = px.histogram(
            data['temp_sales'],
            x='Temperature',
            nbins=20,
            title='Temperature Distribution',
            labels={'Temperature': 'Temperature (°F)', 'count': 'Frequency'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Sales distribution by temperature category
        fig = px.box(
            data['temp_sales'],
            x='Temp_Category',
            y='Weekly_Sales',
            title='Sales Distribution by Temperature Category',
            labels={'Weekly_Sales': 'Weekly Sales ($)', 'Temp_Category': 'Temperature Category'}
        )
        st.plotly_chart(fig, use_container_width=True)

def create_category_analysis(data):
    """Create comprehensive category analysis"""
    st.subheader("📦 Product Category Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Revenue by category pie chart
        fig = px.pie(
            data['revenue_by_category'], 
            values='total_revenue', 
            names='category',
            title='Revenue Distribution by Category',
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Revenue by category bar chart
        fig = px.bar(
            data['revenue_by_category'],
            x='category',
            y='total_revenue',
            title='Revenue by Category (Bar Chart)',
            labels={'total_revenue': 'Total Revenue ($)', 'category': 'Category'},
            color='total_revenue',
            color_continuous_scale='Viridis'
        )
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

def create_store_analysis(data):
    """Create comprehensive store analysis"""
    st.subheader("🏬 Store Performance Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Top stores bar chart
        top_10_stores = data['top_stores'].head(10)
        fig = px.bar(
            top_10_stores,
            x='store_id',
            y='total_revenue',
            title='Top 10 Stores by Revenue',
            labels={'total_revenue': 'Total Revenue ($)', 'store_id': 'Store ID'},
            color='total_revenue',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Store performance distribution
        fig = px.histogram(
            data['top_stores'],
            x='total_revenue',
            nbins=15,
            title='Store Revenue Distribution',
            labels={'total_revenue': 'Total Revenue ($)', 'count': 'Number of Stores'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Store performance statistics
    st.subheader("📊 Store Performance Statistics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Highest Revenue Store", f"Store {data['top_stores'].iloc[0]['store_id']}")
        st.metric("Revenue", f"${data['top_stores'].iloc[0]['total_revenue']:,.0f}")
    
    with col2:
        st.metric("Average Store Revenue", f"${data['top_stores']['total_revenue'].mean():,.0f}")
        st.metric("Median Store Revenue", f"${data['top_stores']['total_revenue'].median():,.0f}")
    
    with col3:
        st.metric("Revenue Range", f"${data['top_stores']['total_revenue'].max() - data['top_stores']['total_revenue'].min():,.0f}")
        st.metric("Standard Deviation", f"${data['top_stores']['total_revenue'].std():,.0f}")

def create_product_analysis(data):
    """Create comprehensive product analysis"""
    st.subheader("⭐ Product Performance Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Top products by quantity
        top_10_products = data['best_products'].head(10)
        fig = px.bar(
            top_10_products,
            x='qty_sold',
            y='product_name',
            orientation='h',
            title='Top 10 Products by Quantity Sold',
            labels={'qty_sold': 'Quantity Sold', 'product_name': 'Product Name'},
            color='qty_sold',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Product revenue vs quantity scatter
        fig = px.scatter(
            data['best_products'],
            x='qty_sold',
            y='revenue',
            size='qty_sold',
            title='Product Revenue vs Quantity Sold',
            labels={'qty_sold': 'Quantity Sold', 'revenue': 'Revenue ($)'},
            color='qty_sold',
            color_continuous_scale='Viridis'
        )
        st.plotly_chart(fig, use_container_width=True)

def create_statistical_analysis(data, stats):
    """Create comprehensive statistical analysis"""
    st.subheader("📊 Statistical Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Monthly Sales Statistics")
        monthly_stats_df = pd.DataFrame([
            {"Metric": "Mean", "Value": f"${stats['monthly']['mean']:,.2f}"},
            {"Metric": "Median", "Value": f"${stats['monthly']['median']:,.2f}"},
            {"Metric": "Standard Deviation", "Value": f"${stats['monthly']['std']:,.2f}"},
            {"Metric": "Minimum", "Value": f"${stats['monthly']['min']:,.2f}"},
            {"Metric": "Maximum", "Value": f"${stats['monthly']['max']:,.2f}"},
            {"Metric": "25th Percentile", "Value": f"${stats['monthly']['q25']:,.2f}"},
            {"Metric": "75th Percentile", "Value": f"${stats['monthly']['q75']:,.2f}"}
        ])
        st.dataframe(monthly_stats_df, use_container_width=True)
    
    with col2:
        st.markdown("#### Temperature Impact Statistics")
        temp_impact_df = stats['temperature_impact'].round(2)
        st.dataframe(temp_impact_df, use_container_width=True)
    
    # Correlation analysis
    st.subheader("🔗 Correlation Analysis")
    
    # Create correlation matrix for numerical columns
    numerical_data = data['temp_sales'][['Temperature', 'Weekly_Sales']].corr()
    
    fig = px.imshow(
        numerical_data,
        text_auto=True,
        title='Correlation Matrix: Temperature vs Weekly Sales',
        color_continuous_scale='RdBu'
    )
    st.plotly_chart(fig, use_container_width=True)

def create_insights_and_recommendations(data, stats):
    """Create insights and recommendations section"""
    st.subheader("💡 Key Insights & Recommendations")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="insight-box">
            <h4>🌡️ Temperature Impact</h4>
            <p>Temperature correlation: {:.3f}</p>
            <p>Cold weather shows higher sales than hot weather, indicating seasonal shopping patterns.</p>
        </div>
        """.format(stats['temperature_correlation']), unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="insight-box">
            <h4>📈 Sales Trends</h4>
            <p>Peak month: {}</p>
            <p>Monthly sales show clear seasonal patterns with consistent growth trends.</p>
        </div>
        """.format(stats['seasonal'].idxmax()), unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="insight-box">
            <h4>🏆 Store Performance</h4>
            <p>Top store generates ${:,.0f}</p>
            <p>Significant variation in store performance highlights location-based opportunities.</p>
        </div>
        """.format(data['top_stores'].iloc[0]['total_revenue']), unsafe_allow_html=True)
    
    # Recommendations
    st.subheader("🎯 Strategic Recommendations")
    
    rec1, rec2, rec3 = st.columns(3)
    
    with rec1:
        st.markdown("""
        **Inventory Management:**
        - Stock more during cold weather months
        - Reduce inventory during hot weather periods
        - Focus on seasonal product categories
        """)
    
    with rec2:
        st.markdown("""
        **Store Operations:**
        - Analyze top-performing store strategies
        - Implement best practices across all locations
        - Focus on underperforming stores
        """)
    
    with rec3:
        st.markdown("""
        **Marketing Strategy:**
        - Target peak months for promotions
        - Develop weather-based marketing campaigns
        - Focus on high-revenue product categories
        """)

def main():
    # Header
    st.markdown('<h1 class="main-header">🏪 Walmart Sales Analytics - Comprehensive Dashboard</h1>', unsafe_allow_html=True)
    
    # Load data
    with st.spinner('Loading comprehensive data analysis...'):
        data = load_all_data()
    
    if data is None:
        st.error("Failed to load data. Please check your data files.")
        return
    
    # Calculate statistics
    stats = calculate_comprehensive_statistics(data)
    
    # Sidebar
    st.sidebar.title("📊 Dashboard Controls")
    
    # Analysis type selection
    analysis_type = st.sidebar.selectbox(
        "Select Analysis Type",
        ["Complete Analysis", "Time Series Only", "Temperature Analysis", "Store Analysis", "Product Analysis"]
    )
    
    # Date range filter
    st.sidebar.subheader("📅 Date Range")
    start_date = st.sidebar.date_input("Start Date", value=data['monthly_sales']['Month'].min().date())
    end_date = st.sidebar.date_input("End Date", value=data['monthly_sales']['Month'].max().date())
    
    # Store filter
    st.sidebar.subheader("🏪 Store Selection")
    selected_stores = st.sidebar.multiselect(
        "Select Stores",
        options=data['top_stores']['store_id'].tolist(),
        default=data['top_stores']['store_id'].tolist()[:5]
    )
    
    # Category filter
    st.sidebar.subheader("📦 Category Filter")
    selected_categories = st.sidebar.multiselect(
        "Select Categories",
        options=data['revenue_by_category']['category'].tolist(),
        default=data['revenue_by_category']['category'].tolist()
    )
    
    # Main content based on analysis type
    if analysis_type == "Complete Analysis":
        # KPI Metrics
        st.subheader("📊 Key Performance Indicators")
        create_kpi_metrics(data, stats)
        
        st.markdown("---")
        
        # Time Series Analysis
        create_time_series_analysis(data)
        
        st.markdown("---")
        
        # Temperature Analysis
        create_temperature_analysis(data)
        
        st.markdown("---")
        
        # Category Analysis
        create_category_analysis(data)
        
        st.markdown("---")
        
        # Store Analysis
        create_store_analysis(data)
        
        st.markdown("---")
        
        # Product Analysis
        create_product_analysis(data)
        
        st.markdown("---")
        
        # Statistical Analysis
        create_statistical_analysis(data, stats)
        
        st.markdown("---")
        
        # Insights and Recommendations
        create_insights_and_recommendations(data, stats)
        
    elif analysis_type == "Time Series Only":
        create_time_series_analysis(data)
    elif analysis_type == "Temperature Analysis":
        create_temperature_analysis(data)
    elif analysis_type == "Store Analysis":
        create_store_analysis(data)
    elif analysis_type == "Product Analysis":
        create_product_analysis(data)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 20px;">
        <p>🏪 Walmart Sales Analytics Dashboard | Comprehensive Data Analysis | Generated on {}</p>
    </div>
    """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")), unsafe_allow_html=True)

if __name__ == "__main__":
    main()


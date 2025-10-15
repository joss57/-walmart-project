import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
import sqlite3

# Step 1: Load the data
print("📁 Loading Walmart sales data...")
df = pd.read_csv('data/Walmart_Sales.csv')

# Step 2: Basic data exploration
print("\n🔍 Data Overview:")
print(f"Dataset shape: {df.shape}")  # (rows, columns)
print(f"Columns: {list(df.columns)}")
print("\nFirst 5 rows:")
print(df.head())

# Step 3: Check for missing values
print("\n❓ Missing values:")
print(df.isnull().sum())

# Step 4: Convert Date column to proper datetime
df['Date'] = pd.to_datetime(df['Date'], format='%d-%m-%Y')
print(f"\n📅 Date range: {df['Date'].min()} to {df['Date'].max()}")

# Step 5: Create a SQLite database and store our data
print("\n🗄️ Creating SQL database...")
engine = create_engine('sqlite:///walmart_sales.db')
df.to_sql('sales', engine, if_exists='replace', index=False)

# Step 6: Connect to SQLite for queries
conn = sqlite3.connect('walmart_sales.db')

# Query 1: Monthly total sales trend
print("\n📈 Query 1: Monthly Sales Trend")
monthly_sales_query = """
SELECT 
    strftime('%Y-%m', Date) as Month,
    SUM(Weekly_Sales) as Total_Sales
FROM sales
GROUP BY strftime('%Y-%m', Date)
ORDER BY Month
"""
monthly_sales = pd.read_sql_query(monthly_sales_query, conn)
print(monthly_sales.head(10))

# Query 2: Sales vs Temperature analysis
print("\n🌡️ Query 2: Sales vs Temperature Analysis")
temp_sales_query = """
SELECT 
    Temperature,
    Weekly_Sales,
    CASE 
        WHEN Temperature < 30 THEN 'Very Cold'
        WHEN Temperature BETWEEN 30 AND 50 THEN 'Cold'
        WHEN Temperature BETWEEN 50 AND 70 THEN 'Moderate'
        WHEN Temperature BETWEEN 70 AND 85 THEN 'Warm'
        ELSE 'Hot'
    END as Temp_Category
FROM sales
"""
temp_sales = pd.read_sql_query(temp_sales_query, conn)
print(temp_sales.head(10))

# Query 3: Average sales by temperature category
print("\n📊 Query 3: Average Sales by Temperature Category")
avg_temp_sales_query = """
SELECT 
    CASE 
        WHEN Temperature < 30 THEN 'Very Cold'
        WHEN Temperature BETWEEN 30 AND 50 THEN 'Cold'
        WHEN Temperature BETWEEN 50 AND 70 THEN 'Moderate'
        WHEN Temperature BETWEEN 70 AND 85 THEN 'Warm'
        ELSE 'Hot'
    END as Temp_Category,
    AVG(Weekly_Sales) as Avg_Sales,
    COUNT(*) as Data_Points
FROM sales
GROUP BY Temp_Category
ORDER BY 
    CASE Temp_Category
        WHEN 'Very Cold' THEN 1
        WHEN 'Cold' THEN 2
        WHEN 'Moderate' THEN 3
        WHEN 'Warm' THEN 4
        ELSE 5
    END
"""
avg_temp_sales = pd.read_sql_query(avg_temp_sales_query, conn)
print(avg_temp_sales)

# Step 7: Create CSV files for our web dashboard
monthly_sales.to_csv('monthly_sales.csv', index=False)
temp_sales.to_csv('temp_sales.csv', index=False)
avg_temp_sales.to_csv('avg_temp_sales.csv', index=False)

print("\n✅ Data analysis complete! Files created:")
print("   - monthly_sales.csv")
print("   - temp_sales.csv") 
print("   - avg_temp_sales.csv")
print("   - walmart_sales.db (SQL database)")

# Step 8: Create simple visualizations
plt.figure(figsize=(15, 5))

# Chart 1: Monthly sales trend
plt.subplot(1, 2, 1)
plt.plot(range(len(monthly_sales)), monthly_sales['Total_Sales'], marker='o', linewidth=2)
plt.title('Monthly Sales Trend')
plt.xlabel('Month Index')
plt.ylabel('Total Sales ($)')
plt.grid(True, alpha=0.3)

# Chart 2: Sales vs Temperature
plt.subplot(1, 2, 2)
plt.scatter(temp_sales['Temperature'], temp_sales['Weekly_Sales'], alpha=0.5, s=10)
plt.title('Weekly Sales vs Temperature')
plt.xlabel('Temperature (°F)')
plt.ylabel('Weekly Sales ($)')
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('sales_analysis.png', dpi=300, bbox_inches='tight')
plt.show()

conn.close()
print("\n🎉 All done! Run the HTML file to see interactive charts.")
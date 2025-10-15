from sqlalchemy import (
    MetaData, Table, Column, Integer, Float, Date
)

meta = MetaData()

dim_store = Table('dim_store', meta,
              Column('store_sk', Integer, primary_key=True),
              Column('Store', Integer, nullable=False)
              )

dim_date = Table('dim_date', meta,
             Column('date_sk', Integer, primary_key=True),
             Column('Date', Date, nullable=False)
             )

fact_sales = Table('fact_sales', meta,
               Column('id', Integer, primary_key=True, autoincrement=True),
               Column('store_sk', Integer, nullable=False),
               Column('date_sk', Integer, nullable=False),
               Column('revenue', Float, nullable=False),
               Column('Holiday_Flag', Integer),
               Column('Temperature', Float),
               Column('Fuel_Price', Float),
               Column('CPI', Float),
               Column('Unemployment', Float)
               )

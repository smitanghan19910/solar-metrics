import streamlit as st
import pandas as pd
import plotly.express as px
import config
import os
from datetime import date, datetime, timedelta
import time
from dateutil.relativedelta import relativedelta

def load_data():
    if not os.path.exists(config.CSV_FILE):
        st.error("No data file found. Run the scraper first.")
        return None
    
    df = pd.read_csv(config.CSV_FILE)

    # Ensure Timestamp is a datetime object
    df['Timestamp'] = pd.to_datetime(df['Timestamp'])

    # Ensure the data columns are numeric (handles cases where data might be strings)
    # Replace 'Live_Data' and 'Cumulative_Data' with your actual CSV headers
    df.iloc[:, 1] = pd.to_numeric(df.iloc[:, 1], errors='coerce') # Live
    df.iloc[:, 2] = pd.to_numeric(df.iloc[:, 2], errors='coerce') # Cumulative
    return df.iloc[:, :3]

def main():
    st.set_page_config(page_title="Device Analytics Dashboard", layout="wide")
    st.title("Advanced Device Analytics")

    df = load_data()
    if df is None: return

    # --- SIDEBAR CONFIGURATION ---
    st.sidebar.header("Analysis Filters")
    view_mode = st.sidebar.selectbox("Select View Mode", 
                                      ["Daily", "Weekly", "Monthly", "Yearly"])

    # --- 1. DAILY VIEW ---
    if view_mode == "Daily":
        today = datetime.now().date()

        # User inputs a specific date
        date_input = st.sidebar.date_input("Select Date", today)
        
        if date_input == today:
            st.subheader("Real-time unit generation (Auto-refreshing):")

            # Use a container for the whole section
            live_container = st.container()

            # This loop keeps the "Live" view updating every 3 seconds
            # while the rest of the app remains static.
            while True:
                # Re-load data inside the loop to get fresh CSV entries
                current_data = load_data()
                
                if current_data is not None and current_data.iloc[-1, 0].date() == today:
                    # Latest 10 rows
                    latest_df = current_data.tail(10).sort_values('Timestamp', ascending=False)
                    
                    # Update Metric
                    last_cum = current_data.iloc[-1, 2] if not current_data.empty else 0
                    st.metric(f"Total units of today:", f"{last_cum:.2f}")
                    
                    # Update Table
                    with live_container:
                        st.dataframe(latest_df, width="stretch")

                    # Filter data for today's generation
                    filtered_df = df[df["Timestamp"].dt.date == today]
                    
                    # Update Graph
                    fig = px.line(filtered_df, x="Timestamp", y="current_data",
                                   title="Recent Live Data Trend", template="plotly_dark")
                    fig.update_xaxes(title_text="Time of the day", range=[f"{pd.to_datetime(f"{today} 05:00:00")}", f"{pd.to_datetime(f"{today} 20:00:00")}"])
                    fig.update_yaxes(title_text="Electricity generation (in Watts)", range=[0, 2500])
                    st.plotly_chart(fig, width="stretch", key="live_graph_key")

                else:
                    st.warning("No data found for today.")
                
                time.sleep(3)
                st.rerun()

        else:
            # Filter data for that specific day's generation
            filtered_df = df[df['Timestamp'].dt.date == date_input]

            if not filtered_df.empty:
                # filtered_df['Time'] = filtered_df['Timestamp'].dt.time
                last_cum = filtered_df.iloc[-1, 2]
                st.metric(f"Total units as on: {date_input.strftime('%d-%m-%Y')}", f"{last_cum:.2f}")
                
                fig = px.line(filtered_df, x="Timestamp", y="current_data",
                               title=f"Live Data Trend for {date_input}", template="plotly_dark")
                fig.update_xaxes(title_text="Time of the day", range=[f"{pd.to_datetime(f"{date_input} 05:00:00")}", f"{pd.to_datetime(f"{date_input} 20:00:00")}"])
                fig.update_yaxes(title_text="Electricity generation (in Watts)", range=[0, 2500])
                st.plotly_chart(fig, width="stretch")

            else:
                st.warning("No data found for the selected date.")

    # --- 2. WEEKLY VIEW ---
    elif view_mode == "Weekly":
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=6)
        
        mask = (df['Timestamp'].dt.date >= start_date) & (df['Timestamp'].dt.date <= end_date)
        weekly_df = df[mask]

        if not weekly_df.empty:            
            # Ensure all 7 days exist in the plot even if no data was sent
            # date_range = pd.date_range(start=start_date, end=end_date, freq="D")
            grouped = weekly_df.set_index('Timestamp').resample('D').max()

            # Sum of max values of the 3rd column for total units of the week
            total_sum = grouped.iloc[:, 1].sum()
            
            st.metric(f"Total units from {start_date} to {end_date}", f"{total_sum:.2f}")
            
            fig = px.bar(grouped, x=grouped.index, y="total_data", text="total_data", 
                        title="Weekly Analysis", template="plotly_dark")
            fig.update_xaxes(title_text="Date", range=[start_date - timedelta(days=1), end_date + timedelta(days=1)])
            fig.update_yaxes(title_text="Electricity generation (in Watts)")
            st.plotly_chart(fig, width="stretch")

        else:
            st.warning("No data found for the selected week.")

    # --- 3. MONTHLY VIEW ---
    elif view_mode == "Monthly":
        now = datetime.now()

        # Option to choose month/year or default to current
        year_val = st.sidebar.number_input("Year", value=now.year)
        month_val = st.sidebar.selectbox("Month", range(1, 13), index=now.month-1)

        start_date = date(year_val, month_val, 1)
        end_date = start_date + relativedelta(months=1) - timedelta(days=1)

        mask = (df['Timestamp'].dt.date >= start_date) & (df['Timestamp'].dt.date <= end_date)
        month_df = df[mask]
        
        if not month_df.empty:
            # Ensure all days of the month exist in the plot even if no data was sent
            grouped_month = month_df.set_index('Timestamp').resample('D').max()
            total_sum = grouped_month.iloc[:, 1].sum()
            
            st.metric(f"Total units of the month {start_date.strftime('%B %Y')}", f"{total_sum:.2f}")
            
            fig = px.bar(grouped_month, x=grouped_month.index, y="total_data", text="total_data", 
                         title=f"Monthly Analysis", template="plotly_dark")
            fig.update_xaxes(title_text="Date", range=[start_date - timedelta(days=1), end_date + timedelta(days=1)])
            fig.update_yaxes(title_text="Electricity generation (in Watts)")
            st.plotly_chart(fig, width="stretch")
        else:
            st.warning("No data found for the selected month.")

    # --- 4. YEARLY VIEW ---
    elif view_mode == "Yearly":
        # Option to choose year or default to current
        year_val = st.sidebar.number_input("Year", value=datetime.now().year)
        yearly_df = df[df['Timestamp'].dt.year == year_val]
        
        if not yearly_df.empty:
            # Group by Month
            grouped_year = yearly_df.set_index('Timestamp').resample('D').max().resample('ME').sum().reset_index().copy()
            grouped_year["Month"] = grouped_year["Timestamp"].dt.strftime("%B %Y")
            grouped_year.drop("Timestamp", axis=1, inplace=True)
            grouped_year.set_index("Month", inplace=True)
            total_sum = grouped_year.iloc[:, 1].sum()
            
            st.metric(f"Total units of the year {year_val}", f"{total_sum:.2f}")
            
            fig = px.bar(grouped_year, x=grouped_year.index, y="total_data", text="total_data", 
                         title=f"Yearly Analysis", template="plotly_dark")
            fig.update_xaxes(title_text="Month")
            fig.update_yaxes(title_text="Electricity generation (in Watts)")
            st.plotly_chart(fig, width="stretch")
        else:
            st.warning("No data found for the selected year.")

if __name__ == "__main__":
    main()
    
import pandas as pd
import config

def get_quick_insights():
    try:
        df = pd.read_csv(config.CSV_FILE).tail(10)
        if df.empty:
            print("No data collected yet.")
            return

        print("\n--- Data Insights ---")
        # Example: Calculate the average of all numeric columns
        numeric_df = df.select_dtypes(include=['number'])
        if not numeric_df.empty:
            print("Averages:")
            print(numeric_df.mean())
        
        # Example: Find the last 5 entries
        print("\nRecent Logs:")
        print(df)
        
    except Exception as e:
        print(f"Analysis Error: {e}")

def main():
    print("This file is not meant to be run separately...")
    print("This file reads the CSV and prints a summary of the data.")

if __name__ == "__main__":
    main()

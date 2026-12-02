import csv
import datetime
import config

def save_to_csv(data_dict):
    if not data_dict:
        return

    if data_dict[config.DATA_SCRIPT_IDENTIFIER] == "":
        return
    
    file_exists = False
    try:
        with open(config.CSV_FILE, "r") as f:
            file_exists = True
    except FileNotFoundError:
        file_exists = False

    with open(config.CSV_FILE, mode="a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            # Write headers: Timestamp + all keys found in the dictionary
            writer.writerow(["Timestamp"] + list(data_dict.keys()))
        
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([now] + list(data_dict.values()))

def main():
    print("This file is not meant to be run separately...")
    print("This file stores measured values to a CSV file for data analytics and visualization purpose.")

if __name__ == "__main__":
    main()

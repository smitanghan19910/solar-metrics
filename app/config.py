DEVICE_IP = "192.168.1.2"
LOGIN_URL = f"http://{DEVICE_IP}"
DATA_URL = f"http://{DEVICE_IP}/status.html"
CSV_FILE = "device_data.csv"

# The specific string that identifies your data block
DATA_SCRIPT_IDENTIFIER = "current_data"

# Analysis Settings
UPDATE_INTERVAL = 3  # Seconds

def main():
    print("This file is not meant to be run separately...")
    print("This file contains configuration details, such as monitoring device's IP, data update interval, etc. for this project to run.")

if __name__ == "__main__":
    main()

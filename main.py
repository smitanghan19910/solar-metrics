from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.firefox import GeckoDriverManager
from selenium.common.exceptions import WebDriverException, InvalidSessionIdException, SessionNotCreatedException, UnexpectedAlertPresentException
from requests import exceptions
import time
import config
import parser
import storage
import analyzer

def create_session():
    options = webdriver.FirefoxOptions()
    # options.add_argument("--headless") # Uncomment to run without opening a window
    driver = webdriver.Firefox(service=Service(GeckoDriverManager().install()), options=options)
    return driver

def main():
    driver = create_session()

    try:        
        print(f"Connecting to {config.LOGIN_URL}...\n")
        
        max_attempts = 5
        
        # Attempts to load the URL until it succeeds.
        while max_attempts > 0:
            # Navigate the browser to the specified URL first time after running the script
            try:
                driver.get(config.DATA_URL)
                print("ACTION REQUIRED: Please enter credentials in the Firefox window now.")
                input("Press ENTER here in this terminal ONLY AFTER you have logged in and see the data page.")
                
                # Credentials may be invalid
                if driver.title == "401 Unauthorized":
                    print("Credential fields cannot be empty...")
                    driver.quit()
                    driver = create_session()
                    continue

                # Assuming credentials are valid
                else:
                    # Initialize the wait object (Wait up to 20 seconds for elements to appear)
                    wait = WebDriverWait(driver, 20)

                    # Wait until the script tag is present in the HTML.
                    wait.until(EC.presence_of_element_located((By.TAG_NAME, "script")))

                    max_attempts = 5
                    
                    break

            # If device is not reachable for a longer period
            # Possible causes may be incorrect IP or unavailability of the device in the network
            
            except UnexpectedAlertPresentException:
                print("Incorrect credentials!")
            
            except WebDriverException:
                if max_attempts > 0:
                    print(f"Device unreachable. Retrying in 3 seconds...")
                    time.sleep(3)
                    print("Connection request sent.")
                    max_attempts -= 1
                    
                if max_attempts == 0:
                    driver.quit()
                    driver = create_session()
                    max_attempts = 5
        
        print("\nStarting Raw Data Inspection...")

        request_count = 0

        # After first successful login, sends requests periodically to the device
        while max_attempts > 0:
            try:
                driver.get(config.DATA_URL)
                
                # Wait until the specific script tag containing our data is present in the HTML.
                wait.until(EC.presence_of_element_located((By.XPATH, f"//script[contains(., '{config.DATA_SCRIPT_IDENTIFIER}')]")))

                max_attempts = 5
                
                raw_html = driver.page_source
                data = parser.extract_variables(raw_html)
                
                if data:
                    storage.save_to_csv(data)
                    print(f"Data saved at {time.strftime('%H:%M:%S')}")

                    # Optional: Run analysis every 10 cycles to not flood the console
                    if request_count == 9:
                        analyzer.get_quick_insights()
                        request_count = 0
                    else:
                        request_count = request_count + 1

                    # Waiting for configured interval before making new request to get the updated data.
                    time.sleep(config.UPDATE_INTERVAL)

                else:
                    print("Data not found in page.")

            except InvalidSessionIdException, SessionNotCreatedException:
                print("Session expired or not successfully created...\n")
                driver.quit()

                print("Creating new session...")
                driver = create_session()

                print(f"Reconnecting to {config.LOGIN_URL}...\n")
                driver.get(config.DATA_URL)
                
                # Initialize the wait object (Wait up to 20 seconds for elements to appear)
                wait = WebDriverWait(driver, 20)
                
                # print("ACTION REQUIRED: Please enter credentials in the Firefox window now.")
                # input("Press ENTER here in this terminal ONLY AFTER you have logged in and see the data page.\n")

            except UnexpectedAlertPresentException:
                print("\nACTION REQUIRED: Please enter credentials in the Firefox window now.")
                input("Press ENTER here in this terminal ONLY AFTER you have logged in and see the data page.")
                        
            except WebDriverException:
                if max_attempts > 0:
                    print(f"Device unreachable. Retrying in 3 seconds...")
                    time.sleep(3)
                    print("Connection request sent.")
                    max_attempts -= 1
                if max_attempts == 0:
                    driver.quit()
                    driver = create_session()
                    
                    # Initialize the wait object (Wait up to 20 seconds for elements to appear)
                    wait = WebDriverWait(driver, 20)
                    
                    max_attempts = 5

    except KeyboardInterrupt:
        print("\nStopping...")
    except Exception as e:
        print("\nSomething went wrong...\n")
        print("Error info:\n\n", e)
    finally:
        driver.quit()

if __name__ == "__main__":
    main()

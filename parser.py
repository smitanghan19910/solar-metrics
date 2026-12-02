import re
from bs4 import BeautifulSoup
import config

def transform_data(extracted_data_dict):
    required_data_parameters = ["current_data", "total_data"]
    
    if extracted_data_dict:
        transformed_data = {name: value for name, value in extracted_data_dict.items() if name in required_data_parameters}
        return transformed_data

    return None

def extract_variables(html_content):
    """Finds the specific script tag and extracts all var name = "value" pairs."""
    soup = BeautifulSoup(html_content, "html.parser")
    
    # Search for the script tag containing your unique identifier
    script_tag = soup.find("script", string=re.compile(r"var " + config.DATA_SCRIPT_IDENTIFIER))
    
    if script_tag:
        # Regex to find all variables: var name = "value";
        matches = re.findall(r'var\s+(\w+)\s*=\s*"(.*?)";', script_tag.string)
        data_dict = {name: value for name, value in matches}
        return transform_data(data_dict)
    
    return None

def main():
    print("This file is not meant to be run separately...")
    print("This file extracts measured values from the javascript code, bundled in the HTML page returned by the monitoring device.")

if __name__ == "__main__":
    main()

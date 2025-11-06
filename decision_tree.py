import json
import logging as log
import log_config

log_config.setup_logging()

class DecisionTree:
    def __init__(self, data):
        self.data = data
        self.input_type = data.get('input_type')  # Determine input type from JSON directly

    def validate_input(self):
        """Check if the input JSON file contains the necessary information"""
        required_fields = ['host_name', 'device_id', 'device_type']
        if self.input_type in ['user_input', 'ticket']:
            for field in required_fields:
                if field not in self.data:
                    log.error(f"Error: Missing {field} in input JSON.")
                    return False
        return True

    def classify_device_issue(self):
        """Classify the issue based on device type and error description"""
        device_type = self.data['device_type'].lower()
        error_message = self.data.get('error_message', '').lower()

        # Classify based on device type and error description
        if 'phone' in device_type:
            return self.classify_phone_issue(error_message)
        elif 'earbuds' in device_type:
            return self.classify_earbuds_issue(error_message)
        else:
            return "Unknown device issue"

    def classify_phone_issue(self, error_message):
        """Classify phone issue based on error message"""
        if 'device unresponsive' in error_message:
            return "Phone device unresponsive"
        elif 'rpc time out' in error_message:
            return "Phone RPC time out"
        elif 'no network' in error_message:
            return "Phone no network"
        else:
            return "Other phone issue"

    def classify_earbuds_issue(self, error_message):
        """Classify earbuds issue based on error message"""
        if 'rpc time out' in error_message:
            return "Earbuds RPC time out"
        elif 'sbl mode' in error_message or 'count establish' in error_message:
            return "Earbuds SBL mode issue"
        elif 'sound' in error_message:
            return "Earbuds sound issue"
        else:
            return "Other earbuds issue"

    def get_solution(self, issue_type):
        """Get solution based on the issue type"""
        solutions = {
            "Phone device unresponsive": "Reboot the device",
            "Phone RPC time out": "Unplug and re-plug USB cable",
            "Phone no network": "Restart Wi-Fi",
            "Earbuds RPC time out": "Unplug and re-plug USB cable",
            "Earbuds SBL mode issue": "Perform a hard reset",
            "Earbuds sound issue": "Check sound settings",
            "Other phone issue": "Provide more information",
            "Other earbuds issue": "Provide more information",
            "Sponge issue": "Please check device and try again.",
            "Mobile harness issue": "Check mobile harness status",
            "Normal, no action required": "No action required",
            "Hard reset required": "Perform a hard reset"
        }
        return solutions.get(issue_type, "Unknown issue, please provide more information")

    def process_input(self):
        """Process input based on its type and structure"""
        if not self.validate_input():
            log.error("Input information is incomplete and cannot be processed.")
            return "Input information is incomplete and cannot be processed.", None  # Ensure it returns two values

        if self.input_type == 'user_input':
            if 'method' in self.data:
                # If 'method' is present, just return the method with empty error_message and original_error_log
                return "", self.data.get('method', 'No method specified')
            else:
                # Otherwise, classify the issue based on error message and return solution
                issue_type = self.classify_device_issue()
                solution = self.get_solution(issue_type)
                return issue_type, solution

        elif self.input_type == 'ticket':
            if 'method' in self.data and 'error_message' not in self.data:
                # If 'method' is present without 'error_message', just return method with empty error_message and original_error_log
                return "", self.data.get('method', 'No method specified')
            elif 'method' in self.data and 'error_message' in self.data:
                # If both 'method' and 'error_message' are present, just return method and original_error_log
                return self.data.get('error_message', ""), self.data.get('method', 'No method specified')
            else:
                # Otherwise, classify the issue based on error message and return solution
                issue_type = self.classify_device_issue()
                solution = self.get_solution(issue_type)
                return issue_type, solution

        elif self.input_type == 'sponge':
            # Handle sponge input type
            error_message = self.data.get('error_message', '').lower()
            if 'device unresponsive' in error_message:
                issue_type = "Phone device unresponsive"
            elif 'rpc time out' in error_message:
                issue_type = "Earbuds RPC time out"
            elif 'no network' in error_message:
                issue_type = "Phone no network"
            elif 'sbl mode' in error_message or 'count establish' in error_message:
                issue_type = "Earbuds SBL mode issue"
            else:
                issue_type = "Other device issue"
            solution = self.get_solution(issue_type)
            return issue_type, solution

        elif self.input_type == 'mobile_harness':
            # Handle mobile harness input type
            status = self.data.get('status', '').lower()
            if status in ['busy', 'idle']:
                issue_type = "Normal, no action required"
                solution = self.get_solution(issue_type)
            else:
                issue_type = "Hard reset required"
                solution = self.get_solution(issue_type)
            return issue_type, solution

        else:
            log.error(f"Unknown input type: {self.input_type}")
            return "Unknown input type", None

    def generate_output(self, issue_type, solution):
        """Generate final output as a JSON"""
        if solution is None:
            log.error("Invalid input or unable to classify issue.")
            return json.dumps({
                "error": "Invalid input or unable to classify issue"
            }, ensure_ascii=False, indent=4)

        output = {
            "host_name": self.data.get('host_name', 'unknown'),
            "device_id": self.data.get('device_id', 'unknown'),
            "device_type": self.data.get('device_type', 'unknown'),
            "analyze": issue_type,  # Changed error_message to analyze
            "strategy": solution,  # Changed method to strategy
            "original_error_log": self.data.get('error_message', '')  # Add original error message, if any
        }
        return json.dumps(output, ensure_ascii=False, indent=4)

# Read JSON file
def read_json_from_file(file_path):
    """Read JSON data from file"""
    log.info(f"Reading JSON data from {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except Exception as e:
        log.error(f"Error reading JSON file: {e}")
        raise

# Main program
if __name__ == "__main__":
    try:
        # Hardcode the file path here
        file_path = "/home/tester/Desktop/decision_tree/decision_tree.json"
        data = read_json_from_file(file_path)  # Read JSON data from the file

        # Create decision tree instance and perform classification
        decision_tree = DecisionTree(data)
        issue_type, solution = decision_tree.process_input()

        # Generate and log output as JSON
        result = decision_tree.generate_output(issue_type, solution)
        log.info(f"Result: {result}")

    except Exception as e:
        log.error(f"An error occurred: {e}")

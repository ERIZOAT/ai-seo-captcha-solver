
import requests
import time
import os

# Your CapSolver API Key
# It's recommended to set this as an environment variable
CAPSOLVER_API_KEY = os.getenv("CAPSOLVER_API_KEY", "YOUR_CAPSOLVER_API_KEY")

def create_capsolver_task(api_key, task_type, website_url, website_key, page_action=None, invisible=False):
    """Creates a reCAPTCHA solving task with CapSolver."""
    task_payload = {
        "type": task_type,
        "websiteURL": website_url,
        "websiteKey": website_key,
    }
    if page_action and ("ReCaptchaV3" in task_type or "Enterprise" in task_type):
        task_payload["pageAction"] = page_action
    if invisible and "ReCaptchaV2" in task_type:
        task_payload["isInvisible"] = True

    payload = {
        "clientKey": api_key,
        "task": task_payload
    }
    try:
        response = requests.post("https://api.capsolver.com/createTask", json=payload)
        response.raise_for_status()
        task_data = response.json()
        if task_data.get("errorId") != 0:
            print(f"Error creating task: {task_data.get("errorDescription")}")
            return None
        return task_data.get("taskId")
    except requests.exceptions.RequestException as e:
        print(f"Network or HTTP error during task creation: {e}")
        return None

def get_capsolver_result(api_key, task_id):
    """Polls CapSolver for the task result."""
    payload = {"clientKey": api_key, "taskId": task_id}
    while True:
        time.sleep(3)  # Wait for 3 seconds before polling
        try:
            response = requests.post("https://api.capsolver.com/getTaskResult", json=payload)
            response.raise_for_status()
            result_data = response.json()
            if result_data.get("status") == "ready":
                return result_data.get("solution", {}).get("gRecaptchaResponse")
            elif result_data.get("status") == "processing"):
                print("CapSolver is processing the reCAPTCHA...")
            else:
                print(f"CapSolver task failed: {result_data.get("errorDescription")}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"Network or HTTP error during result polling: {e}")
            return None

if __name__ == "__main__":
    if CAPSOLVER_API_KEY == "YOUR_CAPSOLVER_API_KEY":
        print("Please replace 'YOUR_CAPSOLVER_API_KEY' with your actual CapSolver API key or set the CAPSOLVER_API_KEY environment variable.")
        exit()

    # Example Usage for reCAPTCHA v2 (The "I'm not a robot" Checkbox)
    print("Attempting to solve reCAPTCHA v2...")
    v2_site_key = "6Le-wvkSAAAAAPBMRTvw0Q4Muexq9bi0DJwx_mJ-" # Example sitekey from Google Demo
    v2_site_url = "https://www.google.com/recaptcha/api2/demo"
    v2_task_id = create_capsolver_task(CAPSOLVER_API_KEY, "ReCaptchaV2TaskProxyLess", v2_site_url, v2_site_key)
    if v2_task_id:
        v2_token = get_capsolver_result(CAPSOLVER_API_KEY, v2_task_id)
        if v2_token:
            print(f"reCAPTCHA v2 Token: {v2_token}")
        else:
            print("Failed to get reCAPTCHA v2 token.")

    # Example Usage for reCAPTCHA v3 (Invisible Behavioral Scoring)
    print("\nAttempting to solve reCAPTCHA v3...")
    v3_site_key = "6Le-wvkSAAAAAPBMRTvw0Q4Muexq9bi0DJwx_kl-" # Example sitekey
    v3_site_url = "https://www.google.com"
    v3_page_action = "homepage" # Specific action for v3
    v3_task_id = create_capsolver_task(CAPSOLVER_API_KEY, "ReCaptchaV3TaskProxyLess", v3_site_url, v3_site_key, page_action=v3_page_action)
    if v3_task_id:
        v3_token = get_capsolver_result(CAPSOLVER_API_KEY, v3_task_id)
        if v3_token:
            print(f"reCAPTCHA v3 Token: {v3_token}")
        else:
            print("Failed to get reCAPTCHA v3 token.")


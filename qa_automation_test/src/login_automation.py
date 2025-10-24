import os
import json
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv


def automate_login(headed=False):
    # Load environment variables from .env file
    load_dotenv()
    email = os.getenv("TEST_EMAIL")
    password = os.getenv("TEST_PASSWORD")
   
    # Validate that credentials are present
    if not email or not password:
        raise ValueError("TEST_EMAIL and TEST_PASSWORD must be set in .env file")
   
    print("Starting login automation...")
   
    with sync_playwright() as p:
        # Launch Chromium browser in headless or headed mode
        browser = p.chromium.launch(headless=not headed)
        page = browser.new_page()
       
        # Initialize variables to store captured data from API response
        jwt_token = None
        api_status = None
       
        def capture_jwt(response):
            """
            Response handler to intercept and capture JWT from login API.
            
            This function is called for every network response. It specifically
            looks for the login API endpoint and extracts the JWT token from
            the response body when the login is successful.
            """
            nonlocal jwt_token, api_status
           
            # Only process responses from the login API endpoint
            if "/api/v1/auth/login" in response.url:
                api_status = response.status
                print(f"Login API response received - Status: {api_status}")
               
                # Process successful login responses
                if response.status == 200:
                    try:
                        # Parse JSON response body
                        data = response.json()
                        
                        # Extract JWT token if present in response
                        if "token" in data:
                            jwt_token = data["token"]
                            print("JWT token captured successfully")
                           
                            # Prepare data structure for auth.json
                            auth_data = {
                                "jwt": jwt_token,
                                "capturedAt": datetime.now(timezone.utc).isoformat()
                            }
                            
                            # Write token and timestamp to auth.json file
                            with open("auth.json", "w") as f:
                                json.dump(auth_data, f, indent=2)
                            print("Token saved to auth.json")
                            
                    except Exception as e:
                        print(f"Error while parsing API response: {e}")
       
        # Register the response handler to intercept network traffic
        page.on("response", capture_jwt)
       
        # Navigate to the login page
        print("Navigating to login page...")
        page.goto("https://app.hibeena.com/login")
       
        # Wait for the email input field to be visible before proceeding
        page.wait_for_selector('#loginForm_email', state="visible")
       
        # Fill in login credentials
        print("Filling in credentials...")
        page.fill('#loginForm_email', email)
        page.fill('#loginForm_password', password)
       
        # Click the login button to submit the form
        print("Submitting login form...")
        page.click('.ant-btn-primary')
       
        # Wait for successful navigation to migration page after login
        page.wait_for_url("**/migration**", timeout=60000)
       
        # Brief wait to ensure the response handler has finished processing
        # This prevents a race condition where assertions run before JWT is captured
        page.wait_for_timeout(1000)
       
        # Verify that login was successful by checking multiple conditions
        assert "migration" in page.url, "Login failed: URL did not change to migration page"
        assert api_status == 200, "Login failed: API did not return 200 status"
        assert jwt_token, "Login failed: JWT token was not captured from response"
       
        # Validate JWT format - should have 3 parts separated by dots
        # (header.payload.signature)
        assert len(jwt_token.split('.')) == 3, "Invalid JWT format detected"
       
        print("Login successful")
        print(f"JWT token validated (length: {len(jwt_token)} characters)")
       
        # In headed mode, wait for user input before closing browser
        if headed:
            input("Press Enter to close the browser...")
       
        browser.close()


if __name__ == "__main__":
    import argparse
   
    # Set up command line argument parsing
    parser = argparse.ArgumentParser(
        description="Automate login and capture JWT token"
    )
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run browser in headed mode (visible window)"
    )
    args = parser.parse_args()
   
    # Execute the automation script
    try:
        automate_login(headed=args.headed)
        print("\nAll tests passed successfully")
    except Exception as e:
        print(f"\nError: {e}")
        exit(1)
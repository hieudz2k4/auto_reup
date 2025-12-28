import subprocess
import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options

def test_attach():
    coccoc_path = "/Applications/CocCoc.app/Contents/MacOS/CocCoc"
    port = 9222
    # Use a specific test profile
    user_data = os.path.join(os.getcwd(), "backend", "test_profile")
    
    cmd = [
        coccoc_path,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={user_data}",
        "--no-first-run",
        "--no-default-browser-check",
        # "--headless" # Keep headed to see if it opens
    ]
    
    print(f"Launching Coc Coc on port {port}...")
    proc = subprocess.Popen(cmd)
    
    # Wait for browser to start
    time.sleep(5)
    
    try:
        print("Attempting to attach Selenium...")
        opts = Options()
        opts.add_experimental_option("debuggerAddress", f"127.0.0.1:{port}")
        # Force a recent stable driver version
        service = Service(ChromeDriverManager(driver_version="131.0.6778.204").install())
        driver = webdriver.Chrome(service=service, options=opts)
        
        print("Attached successfully!")
        driver.get("https://www.google.com")
        print("Navigated to Google. Title:", driver.title)
        
        time.sleep(3)
        # driver.quit() # Caution: driver.quit() closes the browser if attached? Usually yes.
        # But since we manage the process, we might want to just close the session.
        driver.close()
        
    except Exception as e:
        print(f"FAILED to attach: {e}")
    finally:
        print("Terminating Coc Coc process...")
        proc.terminate()

if __name__ == "__main__":
    test_attach()

import asyncio
import os
from playwright.async_api import async_playwright

class SeleniumTikTokUploader:
    def __init__(self):
        pass
    
    async def upload(self, video_path: str, metadata: dict) -> str:
        async with async_playwright() as p:
            # Launch Coc Coc using Playwright
            # We use launch_persistent_context to keep cookies
            user_data_dir = os.path.join(os.getcwd(), "backend", "playwright_tiktok_profile")
            executable_path = "/Applications/CocCoc.app/Contents/MacOS/CocCoc"
            
            print(f"Launching Coc Coc via Playwright...")
            browser = await p.chromium.launch_persistent_context(
                user_data_dir,
                executable_path=executable_path,
                headless=False,
                viewport={"width": 1280, "height": 720},
                # Playwright specific args to avoid detection, though basic
                args=["--no-first-run"] 
            )
            
            page = browser.pages[0] if browser.pages else await browser.new_page()
            
            try:
                print("Navigating to TikTok Upload...")
                await page.goto("https://www.tiktok.com/upload")
                
                # Check for login
                # Playwright selector logic
                if "login" in page.url or await page.get_by_text("Log in").is_visible():
                     print("Please log in to TikTok (Coc Coc). Waiting 60 seconds...")
                     # Wait for URL to change or user action
                     await page.wait_for_timeout(60000)
                
                print("Locating upload input...")
                # Note: Playwright handles file input differently
                # We can use set_input_files
                
                # Check if iframe or main page
                # TikTok often uses an iframe for upload, but main page often works.
                # Let's try to find the input
                async with page.expect_file_chooser() as fc_info:
                    # Sometimes we need to click the upload area to trigger file chooser
                    # OR we can directly set input files if the input is visible/present
                    
                    # Try direct set first
                    upload_input = page.locator('input[type="file"]')
                    if await upload_input.count() > 0:
                        await upload_input.set_input_files(os.path.abspath(video_path))
                    else:
                        # Try clicking the "Select file" button
                        # This selector is fragile and changes
                        # Fallback: Just wait for user to do it if auto fails?
                        # Let's try a generic text match
                        await page.get_by_text("Select video").click()
                        file_chooser = await fc_info.value
                        await file_chooser.set_files(os.path.abspath(video_path))
                
                print("Video uploading initiating...")
                await page.wait_for_timeout(20000) # Wait for upload
                
                # Logic for caption
                # ...
                
                return "Uploaded (Check Browser)"
                
            except Exception as e:
                print(f"Playwright Error: {e}")
                # We raise so backend logs it
                # return f"Error: {e}"
                # But we might want to keep browser open?
                # browser.close() is called at end of context
                raise e
            finally:
                # Give a little time before closing?
                await page.wait_for_timeout(5000)
                await browser.close()

import asyncio
import os
from playwright.async_api import async_playwright

class SeleniumFacebookUploader:
    def __init__(self):
        pass
    
    async def upload(self, video_path: str, metadata: dict) -> str:
        async with async_playwright() as p:
            user_data_dir = os.path.join(os.getcwd(), "backend", "playwright_facebook_profile")
            executable_path = "/Applications/CocCoc.app/Contents/MacOS/CocCoc"
            
            print(f"Launching Coc Coc via Playwright...")
            browser = await p.chromium.launch_persistent_context(
                user_data_dir,
                executable_path=executable_path,
                headless=False,
                viewport={"width": 1280, "height": 720}
            )
            
            page = browser.pages[0] if browser.pages else await browser.new_page()
            
            try:
                print("Opening Facebook Reels...")
                await page.goto("https://www.facebook.com/reels/create")
                
                if "login" in page.url or await page.get_by_role("button", name="Log In").is_visible():
                     print("Please log in to Facebook. Waiting 60 seconds...")
                     await page.wait_for_timeout(60000)
                
                print("Attempting to upload...")
                
                # File input
                upload_input = page.locator('input[type="file"]')
                # Facebook create page usually has a file input
                
                if await upload_input.count() > 0:
                     await upload_input.set_input_files(os.path.abspath(video_path))
                     print("File input set.")
                else:
                    print("Could not find file input. Please drag and drop manually.")
                
                await page.wait_for_timeout(30000)
                return "Process Finished (Check Browser)"

            except Exception as e:
                print(f"Playwright Error: {e}")
                raise e
            finally:
                await page.wait_for_timeout(5000)
                await browser.close()

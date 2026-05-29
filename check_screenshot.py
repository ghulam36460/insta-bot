"""
Quick diagnostic - Check the screenshot to see what Instagram actually showed
"""
from PIL import Image
import os

screenshot_path = "logs/worker_3_verification.png"

if os.path.exists(screenshot_path):
    print("=" * 60)
    print("SCREENSHOT ANALYSIS")
    print("=" * 60)
    
    try:
        img = Image.open(screenshot_path)
        print(f"\n✓ Screenshot found: {screenshot_path}")
        print(f"  Size: {img.width} x {img.height} pixels")
        print(f"  Format: {img.format}")
        
        print("\n📸 Opening screenshot in default viewer...")
        print("   Look for:")
        print("   - Is it on the verification page?")
        print("   - Does it show 'Enter confirmation code'?")
        print("   - Or does it show an error message?")
        print("   - Is there 'suspicious activity' warning?")
        print("   - Is the input field visible?")
        
        img.show()
        
        print("\n" + "=" * 60)
        print("What do you see in the screenshot?")
        print("=" * 60)
        print("1. Verification code page → Instagram wants to send code (good!)")
        print("2. Error message → Instagram blocked the signup (bad)")
        print("3. Still on signup form → Form wasn't submitted (bad)")
        print("4. 'Try again later' → Rate limited (wait & retry)")
        print("5. 'Suspicious activity' → IP/automation detected (need proxy)")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Error opening screenshot: {e}")
        print(f"  Please manually open: {os.path.abspath(screenshot_path)}")
else:
    print(f"✗ Screenshot not found: {screenshot_path}")
    print("  Run the bot system first to generate a screenshot")

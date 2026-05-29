"""
Performance test for the enhanced Instagram multi-bot system
Tests async email checking and other performance improvements
"""
import asyncio
import time
import logging
from instagram_multi_bot_system import EmailManager

# Setup logging
logging.basicConfig(level=logging.INFO)

async def test_async_email_performance():
    """Test async email checking performance"""
    print("=" * 60)
    print("ASYNC EMAIL PERFORMANCE TEST")
    print("=" * 60)

    email_manager = EmailManager()

    # Test email generation
    print("\n1. Testing email generation...")
    email_data = email_manager.generate_email()
    if email_data:
        email = email_data.get('email')
        provider = email_data.get('provider')
        print(f"   ✓ Generated: {email} (provider: {provider})")
    else:
        print("   ✗ Email generation failed")
        return

    # Test sync email checking
    print("\n2. Testing sync email checking (baseline)...")
    start_time = time.time()
    code_sync = email_manager.get_verification_code(email_data, retries=3, wait_between_checks=2)
    sync_time = time.time() - start_time
    print(".2f")

    # Test async email checking
    print("\n3. Testing async email checking (improved)...")
    start_time = time.time()
    code_async = await email_manager.get_verification_code_async(email_data, retries=3, wait_between_checks=1)
    async_time = time.time() - start_time
    print(".2f")

    # Compare performance
    print("\n4. Performance comparison:")
    if async_time < sync_time:
        speedup = sync_time / async_time
        print(".1f")
    else:
        print(".2f")

    print("\n5. Results:")
    print(f"   Sync code found: {code_sync}")
    print(f"   Async code found: {code_async}")

    print("\n" + "=" * 60)
    print("PERFORMANCE TEST COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_async_email_performance())
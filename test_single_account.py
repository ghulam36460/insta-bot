"""
Test single account creation with full debugging
"""
import logging
from instagram_multi_bot_system import AccountGenerator, AdvancedProxyManager

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def test_single_account():
    print("=" * 60)
    print("SINGLE ACCOUNT CREATION TEST")
    print("=" * 60)
    
    # Initialize
    proxy_manager = AdvancedProxyManager()
    account_gen = AccountGenerator(proxy_manager=proxy_manager)
    
    # Test data generation first
    print("\n1. Testing email generation...")
    email_data = account_gen.generate_email()
    if email_data:
        email = email_data.get('email') or email_data.get('address')
        provider = email_data.get('provider')
        print(f"   ✓ Email: {email} (provider: {provider})")
    else:
        print("   ✗ Email generation failed!")
        return
    
    print("\n2. Testing username generation...")
    username = account_gen.generate_username()
    print(f"   ✓ Username: {username}")
    
    print("\n3. Testing password generation...")
    password = account_gen.generate_password()
    print(f"   ✓ Password: {password[:4]}****")
    
    print("\n4. Creating account (with browser visible)...")
    print("   This will open a browser window - watch what happens!")
    
    account_data = {
        'username': username,
        'password': password,
        'email_data': email_data
    }
    
    # Create account
    result = account_gen.create_account_with_data(account_data, 1, 1)
    
    print("\n" + "=" * 60)
    if result:
        print("SUCCESS! Account created:")
        print(f"  Username: {result['username']}")
        print(f"  Email: {result['email']}")
    else:
        print("FAILED! Check the screenshot in logs/ folder")
        print("Common issues:")
        print("  - Instagram detected automation")
        print("  - Email provider is blacklisted")
        print("  - IP is flagged")
        print("  - Too many signups recently")
    print("=" * 60)

if __name__ == "__main__":
    test_single_account()

#!/usr/bin/env python3
"""
Test script for Instagram Multi-Bot System
Validates that all components can be imported and initialized
"""

import sys
import os
import json
from datetime import datetime

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")

    try:
        from instagram_multi_bot_system import InstagramMultiBotSystem, AccountGenerator, BotManager, AnalyticsEngine
        print("✓ Multi-bot system imports successful")
    except ImportError as e:
        print(f"✗ Failed to import multi-bot system: {e}")
        return False

    try:
        from instagram_follower_bot import InstagramFollowerBot
        print("✓ Single bot system imports successful")
    except ImportError as e:
        print(f"✗ Failed to import single bot system: {e}")
        return False

    try:
        from proxy_manager import AdvancedProxyManager
        print("✓ Proxy manager imports successful")
    except ImportError as e:
        print(f"✗ Failed to import proxy manager: {e}")
        return False

    try:
        from faker import Faker
        from selenium import webdriver
        from webdriver_manager.chrome import ChromeDriverManager
        print("✓ External dependencies imports successful")
    except ImportError as e:
        print(f"✗ Failed to import external dependencies: {e}")
        return False

    return True

def test_initialization():
    """Test that components can be initialized"""
    print("\nTesting initialization...")

    try:
        from instagram_multi_bot_system import InstagramMultiBotSystem
        system = InstagramMultiBotSystem("test_account")
        print("✓ Multi-bot system initialization successful")
    except Exception as e:
        print(f"✗ Failed to initialize multi-bot system: {e}")
        return False

    try:
        from proxy_manager import AdvancedProxyManager
        proxy_manager = AdvancedProxyManager()
        print("✓ Proxy manager initialization successful")
    except Exception as e:
        print(f"✗ Failed to initialize proxy manager: {e}")
        return False

    return True

def test_account_generation():
    """Test account generation components"""
    print("\nTesting account generation...")

    try:
        from instagram_multi_bot_system import AccountGenerator
        from proxy_manager import AdvancedProxyManager

        proxy_manager = AdvancedProxyManager()
        generator = AccountGenerator(proxy_manager)

        # Test username generation
        username = generator.generate_username()
        print(f"✓ Generated username: {username}")

        # Test password generation
        password = generator.generate_password()
        print(f"✓ Generated password: {'*' * len(password)}")

        # Test email generation
        email = generator.generate_email()
        print(f"✓ Generated email: {email}")

    except Exception as e:
        print(f"✗ Account generation test failed: {e}")
        return False

    return True

def test_analytics():
    """Test analytics engine"""
    print("\nTesting analytics engine...")

    try:
        from instagram_multi_bot_system import AnalyticsEngine

        analytics = AnalyticsEngine()

        # Test collecting sample results
        sample_results = {
            'attempts': 5,
            'successes': 2,
            'failures': 3,
            'captchas': 1,
            'blocks': 0
        }

        analytics.collect_results(sample_results)
        print("✓ Analytics data collection successful")

        # Test report generation
        report = analytics.generate_report()
        print("✓ Analytics report generation successful")
        if report and 'summary' in report:
            print(f"  - Total attempts: {report['summary'].get('total_attempts', 0)}")
        else:
            print("  - Empty report (no data collected yet)")

    except Exception as e:
        print(f"✗ Analytics test failed: {e}")
        return False

    return True

def test_file_operations():
    """Test file save/load operations"""
    print("\nTesting file operations...")

    try:
        from instagram_multi_bot_system import InstagramMultiBotSystem

        system = InstagramMultiBotSystem("test_account")

        # Test saving accounts (with encrypted passwords)
        test_accounts = [
            {
                'username': 'test_user_1',
                'password_encrypted': system.account_generator.encrypt_password('test_pass_1'),
                'email': 'test1@example.com',
                'full_name': 'Test User 1',
                'created_at': datetime.now().isoformat()
            }
        ]

        system.accounts = test_accounts
        system.save_accounts("test_accounts.json")
        print("✓ Account saving successful")

        # Test loading accounts
        loaded = system.load_accounts("test_accounts.json")
        if loaded and len(loaded) == 1:
            print("✓ Account loading successful")
            # Verify password can be decrypted
            if 'password_encrypted' in loaded[0]:
                decrypted = system.account_generator.decrypt_password(loaded[0]['password_encrypted'])
                if decrypted == 'test_pass_1':
                    print("✓ Password encryption/decryption successful")
                else:
                    print("✗ Password decryption failed")
                    return False
        else:
            print("✗ Account loading failed")
            return False

        # Clean up test file
        if os.path.exists("test_accounts.json"):
            os.remove("test_accounts.json")

    except Exception as e:
        print(f"✗ File operations test failed: {e}")
        return False

    return True

def main():
    """Run all tests"""
    print("=" * 60)
    print("INSTAGRAM MULTI-BOT SYSTEM - VALIDATION TESTS")
    print("=" * 60)
    print("Testing components for educational research tool")
    print("=" * 60)

    tests = [
        ("Import Tests", test_imports),
        ("Initialization Tests", test_initialization),
        ("Account Generation Tests", test_account_generation),
        ("Analytics Tests", test_analytics),
        ("File Operations Tests", test_file_operations)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n{test_name}")
        print("-" * 40)
        if test_func():
            passed += 1
            print(f"✓ {test_name} PASSED")
        else:
            print(f"✗ {test_name} FAILED")

    print("\n" + "=" * 60)
    print(f"TEST RESULTS: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Multi-bot system is ready for educational use.")
        print("\nNext steps:")
        print("1. Run the system: python instagram_multi_bot_system.py")
        print("2. Access dashboard: Open real-time-dashboard.html")
        print("3. Start simulation from dashboard controls")
    else:
        print("❌ Some tests failed. Please check dependencies and fix issues.")

    print("=" * 60)

if __name__ == "__main__":
    main()
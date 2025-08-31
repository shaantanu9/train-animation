#!/usr/bin/env python3
"""
Environment Test Script

Tests all the installed packages and components to ensure everything is working correctly.
"""

import sys
import importlib
import requests
from datetime import datetime


def test_package_import(package_name, description):
    """Test if a package can be imported"""
    try:
        importlib.import_module(package_name)
        print(f"✅ {description}")
        return True
    except ImportError as e:
        print(f"❌ {description} - Error: {e}")
        return False


def test_basic_request():
    """Test basic HTTP request functionality"""
    try:
        response = requests.get("https://httpbin.org/ip", timeout=10)
        if response.status_code == 200:
            print("✅ HTTP Requests (Basic)")
            return True
        else:
            print(f"❌ HTTP Requests (Basic) - Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ HTTP Requests (Basic) - Error: {e}")
        return False


def test_beautifulsoup():
    """Test BeautifulSoup functionality"""
    try:
        from bs4 import BeautifulSoup
        html = "<html><body><h1>Test</h1></body></html>"
        soup = BeautifulSoup(html, 'html.parser')
        title = soup.find('h1').text
        if title == "Test":
            print("✅ BeautifulSoup HTML Parsing")
            return True
        else:
            print("❌ BeautifulSoup HTML Parsing - Unexpected result")
            return False
    except Exception as e:
        print(f"❌ BeautifulSoup HTML Parsing - Error: {e}")
        return False


def test_pandas():
    """Test pandas functionality"""
    try:
        import pandas as pd
        import numpy as np

        # Create a simple DataFrame
        df = pd.DataFrame({'A': [1, 2, 3], 'B': [4, 5, 6]})
        result = df['A'].sum()

        if result == 6:
            print("✅ Pandas Data Processing")
            return True
        else:
            print("❌ Pandas Data Processing - Unexpected result")
            return False
    except Exception as e:
        print(f"❌ Pandas Data Processing - Error: {e}")
        return False


def test_json_operations():
    """Test JSON operations"""
    try:
        import json

        # Test JSON encoding/decoding
        test_data = {"train": "01139", "status": "active", "timestamp": datetime.now().isoformat()}
        json_str = json.dumps(test_data)
        parsed_data = json.loads(json_str)

        if parsed_data["train"] == "01139":
            print("✅ JSON Operations")
            return True
        else:
            print("❌ JSON Operations - Unexpected result")
            return False
    except Exception as e:
        print(f"❌ JSON Operations - Error: {e}")
        return False


def test_project_imports():
    """Test importing our project modules"""
    project_modules = [
        ('html_to_json_parser', 'HTML Parser'),
        ('proxy_manager', 'Proxy Manager'),
        ('user_agent_manager', 'User Agent Manager'),
        ('batch_processor', 'Batch Processor'),
        ('intelligent_train_scraper', 'Intelligent Scraper')
    ]

    all_passed = True

    for module_name, description in project_modules:
        try:
            importlib.import_module(module_name)
            print(f"✅ {description}")
        except ImportError as e:
            print(f"❌ {description} - Error: {e}")
            all_passed = False

    return all_passed


def main():
    """Main test function"""
    print("🚂 Train Data Scraper Environment Test")
    print("=" * 50)
    print(f"Python Version: {sys.version}")
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)

    # Test package imports
    print("\n📦 Package Imports:")
    packages = [
        ('requests', 'HTTP Requests Library'),
        ('bs4', 'BeautifulSoup'),
        ('lxml', 'XML/HTML Parser'),
        ('pandas', 'Data Processing'),
        ('numpy', 'Numerical Computing'),
        ('selenium', 'Web Automation'),
        ('tqdm', 'Progress Bars'),
        ('colorama', 'Terminal Colors'),
        ('fake_useragent', 'Fake User Agents'),
    ]

    package_tests_passed = 0
    for package, description in packages:
        if test_package_import(package, description):
            package_tests_passed += 1

    # Test functionality
    print("\n🔧 Functionality Tests:")
    functionality_tests = [
        test_basic_request,
        test_beautifulsoup,
        test_pandas,
        test_json_operations,
    ]

    functionality_tests_passed = 0
    for test_func in functionality_tests:
        if test_func():
            functionality_tests_passed += 1

    # Test project imports
    print("\n🏗️  Project Modules:")
    project_tests_passed = test_project_imports()

    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)

    total_tests = len(packages) + len(functionality_tests) + 1
    total_passed = package_tests_passed + functionality_tests_passed + (1 if project_tests_passed else 0)

    print(f"Packages: {package_tests_passed}/{len(packages)} passed")
    print(f"Functionality: {functionality_tests_passed}/{len(functionality_tests)} passed")
    print(f"Project Modules: {'✅' if project_tests_passed else '❌'}")
    print(f"Overall: {total_passed}/{total_tests} tests passed")

    if total_passed == total_tests:
        print("\n🎉 All tests passed! Environment is ready for scraping.")
        return True
    else:
        print(f"\n⚠️  {total_tests - total_passed} test(s) failed. Please check the errors above.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

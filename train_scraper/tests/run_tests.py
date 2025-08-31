#!/usr/bin/env python3
"""
Test runner script for the Train Scraper test suite
"""

import sys
import subprocess
from pathlib import Path


def run_single_test():
    """Run the single train scraping test"""
    print("🚂 Running Single Train Scraping Test")
    print("=" * 50)

    test_script = Path(__file__).parent.parent / "test_single_scrape.py"

    try:
        # Run the test script
        result = subprocess.run(
            [sys.executable, str(test_script)],
            input="1\n",  # Choose option 1 (test single train)
            text=True,
            capture_output=True
        )

        print("Test Output:")
        print(result.stdout)

        if result.stderr:
            print("Errors:")
            print(result.stderr)

        return result.returncode == 0

    except Exception as e:
        print(f"Error running test: {e}")
        return False


def run_unit_tests():
    """Run the unit test suite"""
    print("🧪 Running Unit Test Suite")
    print("=" * 50)

    test_script = Path(__file__) / "test_scraper.py"

    try:
        # Run the unit tests
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(Path(__file__).parent), "-p", "test_*.py", "-v"],
            capture_output=True,
            text=True
        )

        print("Test Output:")
        print(result.stdout)

        if result.stderr:
            print("Errors:")
            print(result.stderr)

        return result.returncode == 0

    except Exception as e:
        print(f"Error running tests: {e}")
        return False


def run_environment_test():
    """Run environment test"""
    print("🔧 Running Environment Test")
    print("=" * 50)

    main_script = Path(__file__).parent.parent / "main.py"

    try:
        result = subprocess.run(
            [sys.executable, str(main_script), "test"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent
        )

        print("Test Output:")
        print(result.stdout)

        if result.stderr:
            print("Errors:")
            print(result.stderr)

        return result.returncode == 0

    except Exception as e:
        print(f"Error running environment test: {e}")
        return False


def main():
    """Main test runner"""
    print("🚂 Train Scraper Test Runner")
    print("=" * 70)

    # Change to the train_scraper directory
    scraper_dir = Path(__file__).parent.parent
    import os
    os.chdir(scraper_dir)

    # Ask user which test to run
    print("Choose test to run:")
    print("1. Single train scraping test")
    print("2. Unit test suite")
    print("3. Environment test")
    print("4. Run all tests")

    try:
        choice = input("\nEnter choice (1-4): ").strip()

        if choice == "1":
            success = run_single_test()
        elif choice == "2":
            success = run_unit_tests()
        elif choice == "3":
            success = run_environment_test()
        elif choice == "4":
            print("\nRunning all tests...")
            test1 = run_environment_test()
            test2 = run_unit_tests()
            test3 = run_single_test()
            success = test1 and test2 and test3
        else:
            print("Invalid choice")
            return

        print("\n" + "=" * 70)
        if success:
            print("✅ Test completed successfully!")
        else:
            print("❌ Test failed!")
        print("=" * 70)

    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    except Exception as e:
        print(f"\nUnexpected error: {e}")


if __name__ == "__main__":
    main()

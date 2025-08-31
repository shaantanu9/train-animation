#!/usr/bin/env python3
"""
Train Data Scraper Setup Script

Automated setup for the comprehensive train data scraping environment.
"""

import os
import sys
import subprocess
import json
from pathlib import Path


class SetupManager:
    """Manages the setup process"""

    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.env_path = self.project_root / "train_env"
        self.requirements_file = self.project_root / "requirements.txt"

    def run_command(self, command, description):
        """Run a shell command and handle errors"""
        print(f"🔧 {description}...")
        try:
            result = subprocess.run(
                command,
                shell=True,
                check=True,
                capture_output=True,
                text=True,
                cwd=self.project_root
            )
            print("✅ Done"            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed: {e}")
            if e.stdout:
                print(f"Output: {e.stdout}")
            if e.stderr:
                print(f"Error: {e.stderr}")
            return False

    def check_python_version(self):
        """Check if Python version is compatible"""
        version = sys.version_info
        if version.major >= 3 and version.minor >= 8:
            print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
            return True
        else:
            print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Requires Python 3.8+")
            return False

    def create_virtual_environment(self):
        """Create virtual environment"""
        if self.env_path.exists():
            print("⚠️  Virtual environment already exists")
            return True

        return self.run_command(
            f"python3 -m venv {self.env_path.name}",
            "Creating virtual environment"
        )

    def upgrade_pip(self):
        """Upgrade pip in virtual environment"""
        activate_cmd = f"source {self.env_path}/bin/activate &&"
        return self.run_command(
            f"{activate_cmd} pip install --upgrade pip",
            "Upgrading pip"
        )

    def install_requirements(self):
        """Install requirements"""
        if not self.requirements_file.exists():
            print("❌ requirements.txt not found")
            return False

        activate_cmd = f"source {self.env_path}/bin/activate &&"
        return self.run_command(
            f"{activate_cmd} pip install -r requirements.txt",
            "Installing requirements"
        )

    def create_activation_script(self):
        """Create activation script"""
        script_content = f'''#!/bin/bash
# Train Data Scraper Environment Activation Script

echo "🚂 Activating Train Data Scraper Environment..."

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
ENV_PATH="$SCRIPT_DIR/{self.env_path.name}"

# Check if virtual environment exists
if [ ! -d "$ENV_PATH" ]; then
    echo "❌ Virtual environment not found at $ENV_PATH"
    echo "Please run the setup first."
    exit 1
fi

# Activate the virtual environment
source "$ENV_PATH/bin/activate"

# Set environment variables
export TRAIN_SCRAPER_HOME="$SCRIPT_DIR"
export PYTHONPATH="$SCRIPT_DIR:$PYTHONPATH"

echo "✅ Environment activated successfully!"
echo "📍 Virtual Environment: $ENV_PATH"
echo "🏠 Project Directory: $SCRIPT_DIR"
echo ""
echo "Available scripts:"
echo "  • python batch_processor.py --help"
echo "  • python intelligent_train_scraper.py --help"
echo "  • python html_to_json_parser.py --help"
echo "  • python train_status_scraper.py --help"
echo ""
echo "To deactivate: deactivate"
'''

        script_path = self.project_root / "activate_env.sh"
        try:
            with open(script_path, 'w') as f:
                f.write(script_content)
            os.chmod(script_path, 0o755)
            print("✅ Activation script created")
            return True
        except Exception as e:
            print(f"❌ Failed to create activation script: {e}")
            return False

    def create_project_config(self):
        """Create project configuration file"""
        config = {
            "project_name": "Train Data Scraper",
            "version": "1.0.0",
            "environment": {
                "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
                "virtual_env": str(self.env_path),
                "project_root": str(self.project_root)
            },
            "scraping_config": {
                "max_workers": 5,
                "batch_size": 50,
                "request_delay": [2, 5],
                "max_retries": 3,
                "timeout": 30,
                "proxy_refresh_interval": 300
            },
            "data_config": {
                "output_dir": "batch_train_data",
                "checkpoint_file": "checkpoint.json",
                "date_search_days": 7
            }
        }

        config_path = self.project_root / "config.json"
        try:
            with open(config_path, 'w') as f:
                json.dump(config, f, indent=2)
            print("✅ Project configuration created")
            return True
        except Exception as e:
            print(f"❌ Failed to create config: {e}")
            return False

    def test_environment(self):
        """Test the environment"""
        activate_cmd = f"source {self.env_path}/bin/activate &&"
        return self.run_command(
            f"{activate_cmd} python test_environment.py",
            "Testing environment"
        )

    def run_setup(self):
        """Run the complete setup process"""
        print("🚂 Train Data Scraper Setup")
        print("=" * 50)

        steps = [
            ("Checking Python version", self.check_python_version),
            ("Creating virtual environment", self.create_virtual_environment),
            ("Upgrading pip", self.upgrade_pip),
            ("Installing requirements", self.install_requirements),
            ("Creating activation script", self.create_activation_script),
            ("Creating project config", self.create_project_config),
            ("Testing environment", self.test_environment),
        ]

        completed_steps = 0

        for step_name, step_func in steps:
            if step_func():
                completed_steps += 1
            else:
                print(f"\n❌ Setup failed at: {step_name}")
                break

        print("\n" + "=" * 50)
        print("📊 SETUP SUMMARY")
        print("=" * 50)
        print(f"Completed: {completed_steps}/{len(steps)} steps")

        if completed_steps == len(steps):
            print("\n🎉 Setup completed successfully!")
            print("\nTo activate the environment:")
            print("  ./activate_env.sh")
            print("\nThen run:")
            print("  python batch_processor.py --help")
            return True
        else:
            print(f"\n⚠️  Setup incomplete. {len(steps) - completed_steps} step(s) failed.")
            return False


def main():
    """Main setup function"""
    if len(sys.argv) > 1 and sys.argv[1] == "--help":
        print("Train Data Scraper Setup")
        print("Usage: python setup.py")
        print("\nThis script will:")
        print("  • Create a virtual environment")
        print("  • Install all required packages")
        print("  • Setup activation scripts")
        print("  • Test the environment")
        return

    setup_manager = SetupManager()
    success = setup_manager.run_setup()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

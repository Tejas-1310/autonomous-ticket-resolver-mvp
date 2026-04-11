#!/usr/bin/env python3
"""
Setup demo environment for JIRA automation agent
"""

import os
import shutil
import sys
from pathlib import Path

def setup_demo():
    """Setup demo environment."""
    
    print("🎬 Setting up JIRA Automation Agent Demo")
    print("=" * 50)
    
    try:
        # Create demo directories
        demo_dirs = [
            "demo-project/src",
            "demo-project/tests", 
            "demo-project/docs",
            "logs",
            "data"
        ]
        
        for dir_path in demo_dirs:
            os.makedirs(dir_path, exist_ok=True)
            print(f"✅ Created directory: {dir_path}")
        
        # Create demo files
        demo_files = {
            "demo-project/src/main.py": '''#!/usr/bin/env python3
"""
Demo application for JIRA automation agent
"""

def main():
    print("Hello from demo application!")
    return "Demo completed successfully"

if __name__ == "__main__":
    main()
''',
            "demo-project/src/utils.py": '''"""
Utility functions for demo application
"""

def helper_function():
    """A helper function for demonstration."""
    return "Helper function executed"

def calculate_something(x, y):
    """Calculate something for demo purposes."""
    return x + y
''',
            "demo-project/tests/test_main.py": '''"""
Tests for demo application
"""

import unittest
from src.main import main

class TestMain(unittest.TestCase):
    def test_main(self):
        result = main()
        self.assertEqual(result, "Demo completed successfully")

if __name__ == "__main__":
    unittest.main()
''',
            "demo-project/README.md": '''# Demo Project for JIRA Automation Agent

This is a sample project used to demonstrate the JIRA automation agent capabilities.

## Features
- Automatic ticket updates
- Progress tracking
- Time logging
- Status transitions

## Usage
1. Start the agent with a demo ticket
2. Make changes to files in this project
3. Watch JIRA ticket get updated automatically
''',
            "demo-project/.gitignore": '''__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.env
.vscode/
.idea/
*.log
''',
        }
        
        for file_path, content in demo_files.items():
            with open(file_path, 'w') as f:
                f.write(content)
            print(f"✅ Created file: {file_path}")
        
        # Initialize git repository in demo project
        os.chdir("demo-project")
        os.system("git init")
        os.system("git add .")
        os.system('git commit -m "Initial demo project setup"')
        os.chdir("..")
        print("✅ Initialized git repository")
        
        # Copy environment file if it doesn't exist
        if not os.path.exists(".env") and os.path.exists(".env.example"):
            shutil.copy(".env.example", ".env")
            print("✅ Created .env file from example")
            print("⚠️  Please edit .env file with your JIRA credentials")
        
        print("\n🎉 Demo setup completed successfully!")
        print("\nNext steps:")
        print("1. Edit .env file with your JIRA credentials")
        print("2. Run: python src/agent/test_connection.py")
        print("3. Start demo: python src/agent/main.py --demo-mode")
        
        return True
        
    except Exception as e:
        print(f"❌ Demo setup failed: {e}")
        return False


if __name__ == "__main__":
    success = setup_demo()
    sys.exit(0 if success else 1)

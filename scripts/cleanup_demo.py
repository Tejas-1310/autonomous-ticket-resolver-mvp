#!/usr/bin/env python3
"""
Cleanup demo environment
"""

import os
import shutil
import sys
from pathlib import Path

def cleanup_demo():
    """Cleanup demo environment."""
    
    print("🧹 Cleaning up JIRA Automation Agent Demo")
    print("=" * 50)
    
    try:
        # Remove demo directories
        demo_dirs = [
            "demo-project",
            "logs",
            "data"
        ]
        
        for dir_path in demo_dirs:
            if os.path.exists(dir_path):
                shutil.rmtree(dir_path)
                print(f"✅ Removed directory: {dir_path}")
            else:
                print(f"⚠️  Directory not found: {dir_path}")
        
        # Remove demo files
        demo_files = [
            ".env"
        ]
        
        for file_path in demo_files:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"✅ Removed file: {file_path}")
        
        print("\n🎉 Demo cleanup completed successfully!")
        print("Demo environment has been reset.")
        
        return True
        
    except Exception as e:
        print(f"❌ Demo cleanup failed: {e}")
        return False


if __name__ == "__main__":
    success = cleanup_demo()
    sys.exit(0 if success else 1)

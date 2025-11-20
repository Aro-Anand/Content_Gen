#!/usr/bin/env python3
"""
Verify syntax of all Python files before starting
"""

import ast
import sys
from pathlib import Path

def check_syntax(file_path):
    """Check Python file syntax"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source = f.read()
        
        # Parse the AST
        ast.parse(source, filename=str(file_path))
        return True, None
        
    except SyntaxError as e:
        return False, f"Syntax error: {e}"
    except Exception as e:
        return False, f"Error: {e}"

def main():
    """Main verification function"""
    print("🔍 Verifying Python syntax...")
    
    # Key files to check
    key_files = [
        "main.py",
        "start.py", 
        "app/api/main.py",
        "app/services/agent_service.py",
        "app/services/content_service.py",
        "src/agents/client_agent/agent_executor.py"
    ]
    
    errors = []
    
    for file_path in key_files:
        path = Path(file_path)
        if path.exists():
            is_valid, error = check_syntax(path)
            if is_valid:
                print(f"   ✅ {file_path}")
            else:
                print(f"   ❌ {file_path}: {error}")
                errors.append((file_path, error))
        else:
            print(f"   ⚠️  {file_path}: File not found")
    
    if errors:
        print(f"\n❌ Found {len(errors)} syntax errors:")
        for file_path, error in errors:
            print(f"   {file_path}: {error}")
        return False
    else:
        print("\n✅ All files have valid syntax!")
        return True

if __name__ == "__main__":
    if main():
        print("🚀 Ready to start the system!")
        sys.exit(0)
    else:
        print("🔧 Please fix syntax errors before starting")
        sys.exit(1)

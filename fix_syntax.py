#!/usr/bin/env python3
"""
Fix syntax issues in agent_executor.py
"""

import ast
import sys
from pathlib import Path

def check_and_report_syntax_error():
    """Check syntax and report specific error"""
    file_path = "src/agents/client_agent/agent_executor.py"
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source = f.read()
        
        # Try to parse
        ast.parse(source, filename=file_path)
        print(f"✅ {file_path} has valid syntax")
        return True
        
    except SyntaxError as e:
        print(f"❌ Syntax error in {file_path}:")
        print(f"   Line {e.lineno}: {e.text.strip() if e.text else 'Unknown'}")
        print(f"   Error: {e.msg}")
        
        # Show context around the error
        lines = source.split('\n')
        start_line = max(0, e.lineno - 3)
        end_line = min(len(lines), e.lineno + 2)
        
        print(f"\n   Context:")
        for i in range(start_line, end_line):
            line_num = i + 1
            marker = " -> " if line_num == e.lineno else "    "
            print(f"{marker}{line_num:3d}| {lines[i]}")
        
        return False
        
    except Exception as e:
        print(f"❌ Error reading {file_path}: {e}")
        return False

if __name__ == "__main__":
    if check_and_report_syntax_error():
        sys.exit(0)
    else:
        sys.exit(1)

"""
Cleanup Script - Remove Duplicate and Unnecessary Files
Run this after verifying the new structure works correctly
"""
import os
import shutil
from pathlib import Path

# Define files and directories to remove
TO_REMOVE = {
    "directories": [
        "agents",  # OLD agent implementation
        "a2a_agents",  # Intermediate implementation
        "a2a",  # Custom A2A implementation (replaced by src/core)
        "a2a_sdk",  # Custom SDK (replaced by official a2a-sdk package)
        "temp",  # Temporary files
    ],
    "files": [
        # Test/Demo files
        "demo_a2a_system.py",
        "demo_topic_generation.py",
        "minimal_a2a_test.py",
        "simple_a2a_demo.py",
        "test_imports.py",
        "test_minimal.bat",
        "test_simple_a2a.py",
        "test_ui_fixes.py",
        "test_working_a2a.py",
        "working_a2a_agents.py",
        
        # Old batch scripts
        "run_simple_a2a.bat",
        "start_working_a2a.bat",
        
        # Old documentation (consolidate into main docs)
        "A2A_COMPREHENSIVE_README.md",
        "A2A_IMPLEMENTATION_SUMMARY.md",
        "CURRENT_STATUS.md",
        "SOLUTION_SUMMARY.md",
        "QUICKSTART_A2A.md",
        
        # Duplicate main files
        "main.py",  # If unused
        "quick_start.py",  # If consolidated
    ],
    "keep_as_backup": [
        # These might be useful, move to backup folder instead
        "PROJECT_SUMMARY.md",
        "TROUBLESHOOTING.md",
    ]
}

def create_backup():
    """Create backup directory"""
    backup_dir = Path("backup_old_structure")
    backup_dir.mkdir(exist_ok=True)
    return backup_dir

def safe_remove(path: Path, backup_dir: Path):
    """Safely remove file/dir with backup"""
    if not path.exists():
        print(f"⏭️  Skipping (not found): {path}")
        return
    
    try:
        # Create backup
        backup_path = backup_dir / path.name
        if path.is_dir():
            if backup_path.exists():
                shutil.rmtree(backup_path)
            shutil.copytree(path, backup_path)
            shutil.rmtree(path)
            print(f"🗑️  Removed directory: {path} (backed up)")
        else:
            shutil.copy2(path, backup_path)
            path.unlink()
            print(f"🗑️  Removed file: {path} (backed up)")
    except Exception as e:
        print(f"❌ Error removing {path}: {e}")

def main():
    """Main cleanup function"""
    print("="*60)
    print("Cleanup Script - Remove Old/Duplicate Files")
    print("="*60)
    print()
    
    # Confirm
    print("⚠️  WARNING: This will remove old implementation files!")
    print("📦 All files will be backed up to 'backup_old_structure/'")
    print()
    
    response = input("Continue? (yes/no): ").strip().lower()
    if response != "yes":
        print("❌ Cleanup cancelled.")
        return
    
    # Create backup
    print("\n📦 Creating backup directory...")
    backup_dir = create_backup()
    print(f"✅ Backup directory created: {backup_dir}")
    
    # Remove directories
    print("\n🗑️  Removing old directories...")
    for dir_name in TO_REMOVE["directories"]:
        dir_path = Path(dir_name)
        safe_remove(dir_path, backup_dir)
    
    # Remove files
    print("\n🗑️  Removing old files...")
    for file_name in TO_REMOVE["files"]:
        file_path = Path(file_name)
        safe_remove(file_path, backup_dir)
    
    # Move files to backup (don't delete)
    print("\n📦 Moving files to backup (keeping for reference)...")
    for file_name in TO_REMOVE["keep_as_backup"]:
        file_path = Path(file_name)
        if file_path.exists():
            backup_path = backup_dir / file_name
            shutil.copy2(file_path, backup_path)
            print(f"📄 Backed up: {file_name}")
    
    print("\n" + "="*60)
    print("✅ Cleanup completed successfully!")
    print(f"📦 Backup location: {backup_dir.absolute()}")
    print("\n💡 Next steps:")
    print("   1. Test the new system: python -m src.agents.rlhf_validator_agent")
    print("   2. Run integration tests")
    print("   3. Update UI imports if needed")
    print("   4. If all works, you can delete the backup folder")
    print("="*60)

if __name__ == "__main__":
    main()


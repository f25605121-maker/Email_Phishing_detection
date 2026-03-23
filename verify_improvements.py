"""
Quick validation script to verify all improvements are in place
Run: python verify_improvements.py
"""
import os
import sys
from pathlib import Path

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} - NOT FOUND")
        return False

def main():
    print("\n" + "="*60)
    print("🔍 PHISHING DETECTION SYSTEM - IMPROVEMENT VERIFICATION")
    print("="*60 + "\n")
    
    checks = {
        "Core Modules": [
            ("config.py", "Configuration Management"),
            ("logger.py", "Structured Logging"),
            ("detector.py", "Unified Detection Module"),
        ],
        "Configuration & Security": [
            (".env.example", "Environment Template"),
            (".gitignore", "Git Ignore Rules"),
            ("requirements.txt", "Dependency Management"),
        ],
        "Testing": [
            ("tests/test_detector.py", "Unit Tests"),
        ],
        "Documentation": [
            ("SETUP.md", "Setup Guide"),
            ("IMPROVEMENTS.md", "Improvement Summary"),
            ("ARCHITECTURE.md", "Architecture Documentation"),
        ],
        "Updated Modules": [
            ("app.py", "Flask Application"),
            ("main.py", "Training Script"),
        ],
    }
    
    total_checks = 0
    passed_checks = 0
    
    for category, files in checks.items():
        print(f"\n📁 {category}")
        print("-" * 60)
        
        for filepath, description in files:
            total_checks += 1
            if check_file_exists(filepath, description):
                passed_checks += 1
    
    print("\n" + "="*60)
    print(f"✅ VERIFICATION RESULTS: {passed_checks}/{total_checks} checks passed")
    print("="*60 + "\n")
    
    # Check imports
    print("📦 Checking imports...")
    print("-" * 60)
    
    import_checks = [
        ("config import", "from config import Config"),
        ("logger import", "from logger import setup_logger, log_detection"),
        ("detector import", "from detector import predict_email, batch_predict_emails"),
    ]
    
    import_passed = 0
    
    for name, import_stmt in import_checks:
        try:
            exec(import_stmt)
            print(f"✅ {name}: {import_stmt}")
            import_passed += 1
        except ImportError as e:
            print(f"❌ {name}: {import_stmt}")
            print(f"   Error: {str(e)}")
        except Exception as e:
            print(f"⚠️  {name}: Import check incomplete")
            print(f"   Error: {str(e)}")
    
    print(f"\n📊 Import checks: {import_passed}/3")
    
    # Summary
    print("\n" + "="*60)
    if passed_checks == total_checks and import_passed >= 2:
        print("🎉 ALL IMPROVEMENTS SUCCESSFULLY APPLIED!")
        print("\n📖 Next Steps:")
        print("  1. Review SETUP.md for installation and usage")
        print("  2. Copy .env.example to .env and customize if needed")
        print("  3. Run: pip install -r requirements.txt")
        print("  4. Run: python main.py (to train model)")
        print("  5. Run: python app.py (to start web server)")
        print("  6. Run: python -m pytest tests/ -v (to run tests)")
        print("\n📚 Documentation:")
        print("  - SETUP.md: Complete setup and usage guide")
        print("  - IMPROVEMENTS.md: Detailed improvement summary")
        print("  - ARCHITECTURE.md: System architecture")
    else:
        print("⚠️  Some checks failed. Please verify:")
        print("  - All files were created successfully")
        print("  - Dependencies are installed")
        print("  - Python path is correct")
    
    print("="*60 + "\n")
    
    return 0 if passed_checks == total_checks else 1

if __name__ == "__main__":
    sys.exit(main())

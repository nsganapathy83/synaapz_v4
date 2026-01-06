#!/usr/bin/env python3
"""
Migration Validation Script

This script validates that the column renaming migration was successful
and that all references have been updated correctly.
"""

import sqlite3
import os
import sys

DATABASE = 'synaapz.db'

# Expected new column names
EXPECTED_COLUMNS = [
    'service_component',
    'assigned_to',
    'template_source',
    'blocked_by',
    'file',
    'url',
    'task_group',
    'comments',
    'task_description'
]

# Old columns that should NOT exist
OLD_COLUMNS = [
    'text_col_1',
    'text_col_2',
    'text_col_4',
    'text_col_5',
    'text_col_6',
    'text_col_7',
    'text_col_8',
    'text_col_9',
    'text_col_10'
]

def check_database():
    """Check if database has been migrated"""
    print("\n" + "="*60)
    print(" DATABASE VALIDATION")
    print("="*60)
    
    if not os.path.exists(DATABASE):
        print("✗ Database not found!")
        return False
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Get tasks table columns
    cursor.execute("PRAGMA table_info(tasks)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print("\n1. Checking tasks table columns...")
    
    # Check for new columns
    new_found = []
    new_missing = []
    for col in EXPECTED_COLUMNS:
        if col in column_names:
            new_found.append(col)
            print(f"   ✓ {col}")
        else:
            new_missing.append(col)
            print(f"   ✗ {col} MISSING")
    
    # Check for old columns (should NOT exist)
    old_found = []
    for col in OLD_COLUMNS:
        if col in column_names:
            old_found.append(col)
            print(f"   ✗ {col} STILL EXISTS (should be renamed)")
    
    # Check column_settings
    print("\n2. Checking column_settings table...")
    cursor.execute("SELECT column_name FROM column_settings")
    setting_columns = [row[0] for row in cursor.fetchall()]
    
    settings_ok = True
    for col in EXPECTED_COLUMNS:
        if col in setting_columns:
            print(f"   ✓ {col}")
        else:
            print(f"   ✗ {col} MISSING from column_settings")
            settings_ok = False
    
    for col in OLD_COLUMNS:
        if col in setting_columns:
            print(f"   ✗ {col} STILL in column_settings (should be renamed)")
            settings_ok = False
    
    conn.close()
    
    # Summary
    print("\n" + "="*60)
    print(" VALIDATION SUMMARY")
    print("="*60)
    
    all_ok = (
        len(new_missing) == 0 and
        len(old_found) == 0 and
        settings_ok
    )
    
    if all_ok:
        print("\n✓ Migration appears successful!")
        print(f"  - All {len(EXPECTED_COLUMNS)} new columns found")
        print(f"  - No old columns remain")
        print("  - column_settings updated correctly")
        return True
    else:
        print("\n✗ Migration incomplete or not run!")
        if new_missing:
            print(f"  - Missing new columns: {', '.join(new_missing)}")
        if old_found:
            print(f"  - Old columns still exist: {', '.join(old_found)}")
        if not settings_ok:
            print("  - column_settings not fully updated")
        return False

def check_code_files():
    """Check if code files have been updated"""
    print("\n" + "="*60)
    print(" CODE FILE VALIDATION")
    print("="*60)
    
    issues = []
    
    # Check Python file
    print("\n1. Checking app.py...")
    if os.path.exists('app.py'):
        with open('app.py', 'r') as f:
            content = f.read()
            # These should NOT be in field lists (except comments/loop)
            problematic = [
                "'text_col_1'", "'text_col_2'", "'text_col_4'",
                "'text_col_5'", "'text_col_6'", "'text_col_7'",
                "'text_col_8'", "'text_col_9'", "'text_col_10'"
            ]
            for item in problematic:
                if item in content:
                    # Make sure it's in the field lists, not comments
                    if "optional_fields = [" in content or "updatable_fields = [" in content:
                        count = content.count(item)
                        if count > 0:
                            issues.append(f"app.py contains {item} ({count} times)")
                            print(f"   ✗ Found {item}")
        
        if not issues:
            print("   ✓ No old column names in field lists")
    else:
        print("   ? app.py not found")
    
    # Check JavaScript file
    print("\n2. Checking static/app.js...")
    if os.path.exists('static/app.js'):
        with open('static/app.js', 'r') as f:
            content = f.read()
            for old_col in OLD_COLUMNS:
                count = content.count(old_col)
                if count > 0:
                    issues.append(f"app.js contains {old_col} ({count} times)")
                    print(f"   ✗ Found {old_col} ({count} times)")
        
        if not any(old_col in content for old_col in OLD_COLUMNS):
            print("   ✓ No old column names found")
    else:
        print("   ? static/app.js not found")
    
    # Check database.py
    print("\n3. Checking database.py...")
    if os.path.exists('database.py'):
        with open('database.py', 'r') as f:
            content = f.read()
            # Check table schema
            if 'service_component TEXT' in content:
                print("   ✓ New column names in schema")
            else:
                issues.append("database.py schema not updated")
                print("   ✗ Schema not updated")
    else:
        print("   ? database.py not found")
    
    return len(issues) == 0, issues

if __name__ == '__main__':
    print("\n" + "="*60)
    print(" SYNAAPZ COLUMN MIGRATION VALIDATOR")
    print("="*60)
    
    db_ok = check_database()
    code_ok, code_issues = check_code_files()
    
    print("\n" + "="*60)
    print(" FINAL RESULT")
    print("="*60)
    
    if db_ok and code_ok:
        print("\n✓✓✓ ALL CHECKS PASSED ✓✓✓")
        print("\nMigration is complete and validated!")
        print("You can now start the application.")
        sys.exit(0)
    else:
        print("\n✗✗✗ VALIDATION FAILED ✗✗✗")
        if not db_ok:
            print("\n- Database migration incomplete")
            print("  Run: python3 migrate_columns.py")
        if not code_ok:
            print("\n- Code files not updated:")
            for issue in code_issues:
                print(f"  • {issue}")
        sys.exit(1)

#!/usr/bin/env python3
"""
Migration Script: Rename text_col_* to meaningful column names

This script renames the following columns in the tasks table:
- text_col_1  -> service_component
- text_col_2  -> assigned_to
- text_col_4  -> template_source
- text_col_5  -> blocked_by
- text_col_6  -> file
- text_col_7  -> url
- text_col_8  -> task_group
- text_col_9  -> comments
- text_col_10 -> task_description

Note: text_col_3 is not renamed as it's not mentioned in requirements
"""

import sqlite3
import os
from datetime import datetime

DATABASE = 'synaapz.db'

# Column mappings: old_name -> new_name
COLUMN_MAPPINGS = {
    'text_col_1': 'service_component',
    'text_col_2': 'assigned_to',
    'text_col_4': 'template_source',
    'text_col_5': 'blocked_by',
    'text_col_6': 'file',
    'text_col_7': 'url',
    'text_col_8': 'task_group',
    'text_col_9': 'comments',
    'text_col_10': 'task_description'
}

def backup_database():
    """Create a backup of the database before migration"""
    if os.path.exists(DATABASE):
        backup_name = f"{DATABASE}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        import shutil
        shutil.copy2(DATABASE, backup_name)
        print(f"✓ Database backed up to: {backup_name}")
        return backup_name
    return None

def migrate_database():
    """Perform the column renaming migration"""
    print("Starting database migration...")
    
    # Backup first
    backup_file = backup_database()
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    try:
        # Step 1: Get current table schema
        cursor.execute("PRAGMA table_info(tasks)")
        columns = cursor.fetchall()
        print(f"\n✓ Found {len(columns)} columns in tasks table")
        
        # Step 2: Create new table with renamed columns
        print("\n✓ Creating new tasks table with renamed columns...")
        
        create_new_table = """
        CREATE TABLE tasks_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            status_name TEXT NOT NULL,
            project_id TEXT,
            category_id TEXT,
            subcategory_id TEXT,
            environment_name TEXT,
            priority_name TEXT,
            stage_name TEXT DEFAULT 'Backlog',
            created_at TEXT NOT NULL,
            due_date TEXT,
            reminder_date TEXT,
            is_archived INTEGER NOT NULL DEFAULT 0,
            archived_at TEXT,
            is_deleted INTEGER NOT NULL DEFAULT 0,
            deleted_at TEXT,
            service_component TEXT,
            assigned_to TEXT,
            text_col_3 TEXT,
            template_source TEXT,
            blocked_by TEXT,
            file TEXT,
            url TEXT,
            task_group TEXT,
            comments TEXT,
            task_description TEXT,
            FOREIGN KEY (project_id) REFERENCES projects (prj_id),
            FOREIGN KEY (category_id) REFERENCES categories (cat_id),
            FOREIGN KEY (subcategory_id) REFERENCES subcategories (scat_id),
            FOREIGN KEY (environment_name) REFERENCES lkp_environment (name),
            FOREIGN KEY (priority_name) REFERENCES lkp_priority (name),
            FOREIGN KEY (status_name) REFERENCES lkp_status (name),
            FOREIGN KEY (stage_name) REFERENCES lkp_stage (name)
        );
        """
        cursor.execute(create_new_table)
        print("✓ New table created")
        
        # Step 3: Copy all data from old table to new table
        print("\n✓ Copying data from old table to new table...")
        
        copy_data = """
        INSERT INTO tasks_new (
            id, title, status_name, project_id, category_id, subcategory_id,
            environment_name, priority_name, stage_name, created_at, due_date,
            reminder_date, is_archived, archived_at, is_deleted, deleted_at,
            service_component, assigned_to, text_col_3, template_source, blocked_by,
            file, url, task_group, comments, task_description
        )
        SELECT 
            id, title, status_name, project_id, category_id, subcategory_id,
            environment_name, priority_name, stage_name, created_at, due_date,
            reminder_date, is_archived, archived_at, is_deleted, deleted_at,
            text_col_1, text_col_2, text_col_3, text_col_4, text_col_5,
            text_col_6, text_col_7, text_col_8, text_col_9, text_col_10
        FROM tasks;
        """
        cursor.execute(copy_data)
        
        rows_copied = cursor.rowcount
        print(f"✓ Copied {rows_copied} rows")
        
        # Step 4: Drop old table
        print("\n✓ Dropping old table...")
        cursor.execute("DROP TABLE tasks")
        
        # Step 5: Rename new table to original name
        print("✓ Renaming new table to 'tasks'...")
        cursor.execute("ALTER TABLE tasks_new RENAME TO tasks")
        
        # Step 6: Update column_settings table
        print("\n✓ Updating column_settings table...")
        
        for old_col, new_col in COLUMN_MAPPINGS.items():
            # Check if old column exists in column_settings
            cursor.execute("SELECT column_name, display_name FROM column_settings WHERE column_name = ?", (old_col,))
            result = cursor.fetchone()
            
            if result:
                old_display_name = result[1]
                print(f"  - Updating {old_col} -> {new_col} (was: {old_display_name})")
                
                cursor.execute("""
                    UPDATE column_settings 
                    SET column_name = ? 
                    WHERE column_name = ?
                """, (new_col, old_col))
        
        # Commit all changes
        conn.commit()
        print("\n" + "="*60)
        print("✓ Migration completed successfully!")
        print("="*60)
        print(f"\nBackup file: {backup_file}")
        print("\nColumn mappings applied:")
        for old_col, new_col in COLUMN_MAPPINGS.items():
            print(f"  {old_col:15} -> {new_col}")
        
    except Exception as e:
        conn.rollback()
        print(f"\n✗ Migration failed: {e}")
        print(f"\nDatabase has been rolled back.")
        print(f"Original backup is still available: {backup_file}")
        raise
    
    finally:
        conn.close()

if __name__ == '__main__':
    print("="*60)
    print(" DATABASE COLUMN MIGRATION")
    print("="*60)
    print("\nThis will rename text_col_* columns to meaningful names.")
    print("\nWARNING: This will modify your database!")
    print("A backup will be created automatically.")
    
    response = input("\nDo you want to proceed? (yes/no): ")
    
    if response.lower() == 'yes':
        migrate_database()
    else:
        print("\nMigration cancelled.")

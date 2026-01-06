import sqlite3
import os
from datetime import datetime

DATABASE = 'synaapz.db'

# Subtasks table for checklist items
SUBTASKS_TABLE = """
CREATE TABLE IF NOT EXISTS subtasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_task_id INTEGER NOT NULL,
    parent_subtask_id INTEGER DEFAULT NULL,
    title TEXT NOT NULL,
    is_completed INTEGER DEFAULT 0,
    sort_order INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (parent_subtask_id) REFERENCES subtasks(id) ON DELETE CASCADE
);
"""

STATUS_LOOKUPS = """
CREATE TABLE IF NOT EXISTS lkp_status (
    name TEXT PRIMARY KEY NOT NULL,
    sort_order INTEGER
);
"""

STAGE_LOOKUPS = """
CREATE TABLE IF NOT EXISTS lkp_stage (
    name TEXT PRIMARY KEY NOT NULL,
    sort_order INTEGER,
    color TEXT
);
"""

PRIORITY_LOOKUPS = """
CREATE TABLE IF NOT EXISTS lkp_priority (
    name TEXT PRIMARY KEY NOT NULL,
    sort_order INTEGER
);
"""

ENVIRONMENT_LOOKUPS = """
CREATE TABLE IF NOT EXISTS lkp_environment (
    name TEXT PRIMARY KEY NOT NULL,
    status TEXT
);
"""

CATEGORIES_TABLE = """
CREATE TABLE IF NOT EXISTS categories (
    cat_id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    status TEXT
);
"""

SUBCATEGORIES_TABLE = """
CREATE TABLE IF NOT EXISTS subcategories (
    scat_id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    status TEXT,
    category_id TEXT,
    FOREIGN KEY (category_id) REFERENCES categories (cat_id)
);
"""

PROJECTS_TABLE = """
CREATE TABLE IF NOT EXISTS projects (
    prj_id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    status TEXT,
    start_date TEXT,
    end_date TEXT,
    is_deleted INTEGER NOT NULL DEFAULT 0,
    deleted_at TEXT
);
"""

USER_PREFERENCES_TABLE = """
CREATE TABLE IF NOT EXISTS user_preferences (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT DEFAULT 'default',
    preference_key TEXT NOT NULL,
    preference_value TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, preference_key)
);
"""

COLUMN_SETTINGS_TABLE = """
CREATE TABLE IF NOT EXISTS column_settings (
    column_name TEXT PRIMARY KEY NOT NULL,
    display_name TEXT NOT NULL,
    column_type TEXT NOT NULL,
    is_visible INTEGER NOT NULL DEFAULT 1,
    is_default INTEGER NOT NULL DEFAULT 1,
    is_locked INTEGER NOT NULL DEFAULT 0,
    is_filterable INTEGER NOT NULL DEFAULT 0,
    sort_order INTEGER NOT NULL DEFAULT 0
);
"""

# ============================================================================
#                           WIKI SYSTEM TABLES
# ============================================================================

WIKI_CATEGORIES_TABLE = """
CREATE TABLE IF NOT EXISTS wiki_categories (
    cat_id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    sort_order INTEGER,
    status TEXT DEFAULT 'active'
);
"""

WIKI_SUBCATEGORIES_TABLE = """
CREATE TABLE IF NOT EXISTS wiki_subcategories (
    scat_id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    category_id TEXT,
    sort_order INTEGER,
    status TEXT DEFAULT 'active',
    FOREIGN KEY (category_id) REFERENCES wiki_categories (cat_id)
);
"""

WIKI_PROJECTS_TABLE = """
CREATE TABLE IF NOT EXISTS wiki_projects (
    prj_id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    sort_order INTEGER,
    status TEXT DEFAULT 'active'
);
"""

WIKI_GROUPS_TABLE = """
CREATE TABLE IF NOT EXISTS wiki_groups (
    grp_id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    sort_order INTEGER,
    status TEXT DEFAULT 'active'
);
"""

WIKI_TAGS_TABLE = """
CREATE TABLE IF NOT EXISTS wiki_tags (
    tag_id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL UNIQUE,
    color TEXT DEFAULT '#007bff'
);
"""

WIKI_PAGES_TABLE = """
CREATE TABLE IF NOT EXISTS wiki_pages (
    page_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT,
    category_id TEXT,
    subcategory_id TEXT,
    project_id TEXT,
    group_id TEXT,
    tags TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    is_deleted INTEGER DEFAULT 0,
    is_archived INTEGER DEFAULT 0,
    FOREIGN KEY (category_id) REFERENCES wiki_categories (cat_id),
    FOREIGN KEY (subcategory_id) REFERENCES wiki_subcategories (scat_id),
    FOREIGN KEY (project_id) REFERENCES wiki_projects (prj_id),
    FOREIGN KEY (group_id) REFERENCES wiki_groups (grp_id)
);
"""

WIKI_BUTTON_LABELS_TABLE = """
CREATE TABLE IF NOT EXISTS wiki_button_labels (
    id INTEGER PRIMARY KEY,
    label TEXT NOT NULL,
    hierarchy_type TEXT NOT NULL
);
"""

FAQ_PAGES_TABLE = """
CREATE TABLE IF NOT EXISTS faq_pages (
    page_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""

TASKS_TABLE = """
CREATE TABLE IF NOT EXISTS tasks (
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
    recurrence_type TEXT,
    recurrence_parent_id INTEGER,
    recurrence_instance_date TEXT,
    wiki_links TEXT,
    FOREIGN KEY (project_id) REFERENCES projects (prj_id),
    FOREIGN KEY (category_id) REFERENCES categories (cat_id),
    FOREIGN KEY (subcategory_id) REFERENCES subcategories (scat_id),
    FOREIGN KEY (environment_name) REFERENCES lkp_environment (name),
    FOREIGN KEY (priority_name) REFERENCES lkp_priority (name),
    FOREIGN KEY (status_name) REFERENCES lkp_status (name),
    FOREIGN KEY (stage_name) REFERENCES lkp_stage (name),
    FOREIGN KEY (recurrence_parent_id) REFERENCES tasks (id)
);
"""

INITIAL_STATUS = [
    # No default data - user will add their own
]

INITIAL_PRIORITY = [
    # No default data - user will add their own
]

INITIAL_STAGE = [
    # No default data - user will add their own
]

INITIAL_ENVIRONMENT = [
    # No default data - user will add their own
]

INITIAL_CATEGORIES = [
    # No default data - user will add their own
]

INITIAL_PROJECTS = [
    # No default data - user will add their own
]

INITIAL_SUBCATEGORIES = [
    # No default data - user will add their own
]

INITIAL_COLUMN_SETTINGS = [
    # Primary (always visible, locked)
    ('id', 'Task ID', 'number', 1, 1, 1, 0, 0),
    ('title', 'Task Name', 'text', 1, 1, 1, 0, 1),
    ('status_name', 'Status', 'lookup_status', 1, 1, 1, 1, 2),
    
    # Task Content
    ('task_description', 'Task Description', 'text', 1, 1, 0, 0, 3),
    ('comments', 'Comments', 'text', 1, 1, 0, 0, 4),
    ('url', 'URL', 'text', 1, 1, 0, 0, 5),
    ('file', 'File', 'text', 1, 1, 0, 0, 6),
    
    # Task Category
    ('task_group', 'Task Group', 'text', 1, 1, 0, 0, 7),
    ('project_id', 'Task Project', 'lookup_projects', 1, 1, 0, 1, 8),
    ('subcategory_id', 'Sub-Category', 'lookup_subcategories', 1, 1, 0, 1, 9),
    ('category_id', 'Category', 'lookup_categories', 0, 1, 0, 1, 10),
    
    # Task Data
    ('stage_name', 'Stage', 'lookup_stage', 1, 1, 0, 0, 11),
    ('assigned_to', 'Assigned To', 'text', 1, 1, 0, 0, 12),
    ('priority_name', 'Priority', 'lookup_priority', 1, 1, 0, 1, 13),
    ('environment_name', 'Environment', 'lookup_environment', 0, 1, 0, 0, 14),
    ('service_component', 'Service/Component', 'text', 0, 1, 0, 0, 15),
    
    # Task Dates
    ('due_date', 'Due Date', 'date', 1, 1, 0, 0, 16),
    ('reminder_date', 'Reminder Date', 'date', 0, 1, 0, 0, 17),
    ('created_at', 'Created Date', 'date', 0, 1, 0, 0, 18),
    
    # Column Section (all other properties)
    ('text_col_3', 'Stakeholders', 'text', 0, 0, 0, 0, 19),
    ('template_source', 'Template Source', 'text', 0, 0, 0, 0, 20),
    ('blocked_by', 'Blocked By', 'text', 0, 0, 0, 0, 21),
    ('wiki_links', 'Wiki Links', 'text', 0, 1, 0, 0, 22),
    ('recurrence_type', 'Recurrence', 'text', 1, 0, 0, 0, 22),
]

def init_db():
    conn = None
    try:
        db_exists = os.path.exists(DATABASE)
        
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        def insert_data_if_empty(table_name, data, columns):
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            
            if count == 0:
                print(f"Inserting initial data into {table_name}...")
                placeholders = ', '.join(['?'] * len(columns))
                sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
                cursor.executemany(sql, data)

        cursor.execute(STATUS_LOOKUPS)
        cursor.execute(STAGE_LOOKUPS)
        cursor.execute(PRIORITY_LOOKUPS)
        cursor.execute(ENVIRONMENT_LOOKUPS)
        cursor.execute(CATEGORIES_TABLE)
        cursor.execute(PROJECTS_TABLE)
        cursor.execute(SUBCATEGORIES_TABLE)
        cursor.execute(USER_PREFERENCES_TABLE)
        cursor.execute(COLUMN_SETTINGS_TABLE)
        cursor.execute(TASKS_TABLE)
        cursor.execute(SUBTASKS_TABLE)
        
        # New Wiki System Tables
        cursor.execute(WIKI_CATEGORIES_TABLE)
        cursor.execute(WIKI_SUBCATEGORIES_TABLE)
        cursor.execute(WIKI_PROJECTS_TABLE)
        cursor.execute(WIKI_GROUPS_TABLE)
        cursor.execute(WIKI_TAGS_TABLE)
        cursor.execute(WIKI_PAGES_TABLE)
        cursor.execute(WIKI_BUTTON_LABELS_TABLE)
        
        cursor.execute(FAQ_PAGES_TABLE)

        # Migration: Add color column to lkp_stage if it doesn't exist
        try:
            cursor.execute("SELECT color FROM lkp_stage LIMIT 1")
        except sqlite3.OperationalError:
            # Column doesn't exist, add it
            cursor.execute("ALTER TABLE lkp_stage ADD COLUMN color TEXT")
            print("✅ Added color column to lkp_stage table")
        
        # Migration: Drop old wiki tables and create new hierarchical system
        try:
            # Check if old wiki_groups table exists (old schema)
            cursor.execute("SELECT group_id FROM wiki_groups LIMIT 1")
            # Old schema exists, drop it
            print("🔄 Migrating wiki to new hierarchical system...")
            cursor.execute("DROP TABLE IF EXISTS wiki_pages")
            cursor.execute("DROP TABLE IF EXISTS wiki_groups")
            # Recreate with new schema
            cursor.execute(WIKI_CATEGORIES_TABLE)
            cursor.execute(WIKI_SUBCATEGORIES_TABLE)
            cursor.execute(WIKI_PROJECTS_TABLE)
            cursor.execute(WIKI_GROUPS_TABLE)
            cursor.execute(WIKI_TAGS_TABLE)
            cursor.execute(WIKI_PAGES_TABLE)
            cursor.execute(WIKI_BUTTON_LABELS_TABLE)
            print("✅ Wiki migrated to hierarchical system")
        except sqlite3.OperationalError:
            # New schema already exists or tables don't exist yet
            pass
        
        # Migration: Add reminder_date column to tasks if it doesn't exist
        try:
            cursor.execute("SELECT reminder_date FROM tasks LIMIT 1")
        except sqlite3.OperationalError:
            # Column doesn't exist, add it
            cursor.execute("ALTER TABLE tasks ADD COLUMN reminder_date TEXT")
            print("✅ Added reminder_date column to tasks table")
        
        # Migration: Add wiki_links column to tasks if it doesn't exist
        try:
            cursor.execute("SELECT wiki_links FROM tasks LIMIT 1")
        except sqlite3.OperationalError:
            # Column doesn't exist, add it
            cursor.execute("ALTER TABLE tasks ADD COLUMN wiki_links TEXT")
            print("✅ Added wiki_links column to tasks table")
        
        # Migration: Add is_deleted and deleted_at columns to projects if they don't exist
        try:
            cursor.execute("SELECT is_deleted FROM projects LIMIT 1")
        except sqlite3.OperationalError:
            # Columns don't exist, add them
            cursor.execute("ALTER TABLE projects ADD COLUMN is_deleted INTEGER NOT NULL DEFAULT 0")
            cursor.execute("ALTER TABLE projects ADD COLUMN deleted_at TEXT")
            print("✅ Added is_deleted and deleted_at columns to projects table")
        
        # Migration: Add reminder_date to column_settings if it doesn't exist
        # Only for EXISTING databases (check if other columns exist first)
        cursor.execute("SELECT COUNT(*) FROM column_settings")
        column_count = cursor.fetchone()[0]
        
        if column_count > 0:  # Existing database with columns
            cursor.execute("SELECT COUNT(*) FROM column_settings WHERE column_name = 'reminder_date'")
            if cursor.fetchone()[0] == 0:
                cursor.execute("""
                    INSERT INTO column_settings (column_name, display_name, column_type, is_visible, is_default, is_locked, is_filterable, sort_order)
                    VALUES ('reminder_date', 'Reminder Date', 'date', 0, 1, 0, 0, 17)
                """)
                # Update sort_order for created_at and others
                cursor.execute("UPDATE column_settings SET sort_order = 18 WHERE column_name = 'created_at'")
                cursor.execute("UPDATE column_settings SET sort_order = 19 WHERE column_name = 'text_col_3'")
                cursor.execute("UPDATE column_settings SET sort_order = 20 WHERE column_name = 'template_source'")
                cursor.execute("UPDATE column_settings SET sort_order = 21 WHERE column_name = 'blocked_by'")
                print("✅ Added reminder_date to column_settings")
        # For new databases, reminder_date is already in INITIAL_COLUMN_SETTINGS
        
        # Migration: Add wiki_links to column_settings if it doesn't exist
        if column_count > 0:  # Existing database
            cursor.execute("SELECT COUNT(*) FROM column_settings WHERE column_name = 'wiki_links'")
            if cursor.fetchone()[0] == 0:
                cursor.execute("""
                    INSERT INTO column_settings (column_name, display_name, column_type, is_visible, is_default, is_locked, is_filterable, sort_order)
                    VALUES ('wiki_links', 'Wiki Links', 'text', 0, 1, 0, 0, 22)
                """)
                print("✅ Added wiki_links to column_settings")
        
        # Migration: Reorganize column sort orders to match new section structure
        # This updates existing databases to have proper ordering
        if column_count > 0:  # Existing database
            print("✅ Reorganizing column sort orders...")
            # Task Content
            cursor.execute("UPDATE column_settings SET sort_order = 3 WHERE column_name = 'task_description'")
            cursor.execute("UPDATE column_settings SET sort_order = 4 WHERE column_name = 'comments'")
            cursor.execute("UPDATE column_settings SET sort_order = 5 WHERE column_name = 'url'")
            cursor.execute("UPDATE column_settings SET sort_order = 6 WHERE column_name = 'file'")
            
            # Task Category
            cursor.execute("UPDATE column_settings SET sort_order = 7 WHERE column_name = 'task_group'")
            cursor.execute("UPDATE column_settings SET sort_order = 8 WHERE column_name = 'project_id'")
            cursor.execute("UPDATE column_settings SET sort_order = 9 WHERE column_name = 'subcategory_id'")
            cursor.execute("UPDATE column_settings SET sort_order = 10 WHERE column_name = 'category_id'")
            
            # Task Data
            cursor.execute("UPDATE column_settings SET sort_order = 11 WHERE column_name = 'stage_name'")
            cursor.execute("UPDATE column_settings SET sort_order = 12 WHERE column_name = 'assigned_to'")
            cursor.execute("UPDATE column_settings SET sort_order = 13 WHERE column_name = 'priority_name'")
            cursor.execute("UPDATE column_settings SET sort_order = 14 WHERE column_name = 'environment_name'")
            cursor.execute("UPDATE column_settings SET sort_order = 15 WHERE column_name = 'service_component'")
            
            # Task Dates
            cursor.execute("UPDATE column_settings SET sort_order = 16 WHERE column_name = 'due_date'")
            cursor.execute("UPDATE column_settings SET sort_order = 17 WHERE column_name = 'reminder_date'")
            cursor.execute("UPDATE column_settings SET sort_order = 18 WHERE column_name = 'created_at'")
            
            # Column Section
            cursor.execute("UPDATE column_settings SET sort_order = 19 WHERE column_name = 'text_col_3'")
            cursor.execute("UPDATE column_settings SET sort_order = 20 WHERE column_name = 'template_source'")
            cursor.execute("UPDATE column_settings SET sort_order = 21 WHERE column_name = 'blocked_by'")
            
            # Update visibility and filter flags
            cursor.execute("UPDATE column_settings SET is_visible = 1 WHERE column_name = 'stage_name'")
            cursor.execute("UPDATE column_settings SET is_visible = 1 WHERE column_name = 'due_date'")
            cursor.execute("UPDATE column_settings SET is_filterable = 0 WHERE column_name = 'stage_name'")
            cursor.execute("UPDATE column_settings SET is_filterable = 0 WHERE column_name = 'environment_name'")
            print("✅ Column sort orders reorganized")
        
        # Migration: Add recurrence fields to tasks table
        try:
            cursor.execute("SELECT recurrence_type FROM tasks LIMIT 1")
        except sqlite3.OperationalError:
            # Columns don't exist, add them
            cursor.execute("ALTER TABLE tasks ADD COLUMN recurrence_type TEXT")
            cursor.execute("ALTER TABLE tasks ADD COLUMN recurrence_parent_id INTEGER")
            cursor.execute("ALTER TABLE tasks ADD COLUMN recurrence_instance_date TEXT")
            print("✅ Added recurrence fields to tasks table")
        
        # Migration: Add recurrence_type to column_settings if it doesn't exist
        if column_count > 0:
            cursor.execute("SELECT COUNT(*) FROM column_settings WHERE column_name = 'recurrence_type'")
            if cursor.fetchone()[0] == 0:
                cursor.execute("""
                    INSERT INTO column_settings (column_name, display_name, column_type, is_visible, is_default, is_locked, is_filterable, sort_order)
                    VALUES ('recurrence_type', 'Recurrence', 'text', 1, 0, 0, 0, 22)
                """)
                print("✅ Added recurrence_type to column_settings")
            else:
                # If it exists, make sure it's visible
                cursor.execute("UPDATE column_settings SET is_visible = 1 WHERE column_name = 'recurrence_type'")
                print("✅ Updated recurrence_type to be visible")
        
        # Initialize wiki button labels if empty
        cursor.execute("SELECT COUNT(*) FROM wiki_button_labels")
        if cursor.fetchone()[0] == 0:
            default_buttons = [
                (1, 'Category', 'category'),
                (2, 'Sub-Category', 'subcategory'),
                (3, 'Project', 'project'),
                (4, 'Group', 'group'),
                (5, 'All Pages', 'flat')
            ]
            cursor.executemany(
                "INSERT INTO wiki_button_labels (id, label, hierarchy_type) VALUES (?, ?, ?)",
                default_buttons
            )
            print("✅ Initialized wiki button labels")

        insert_data_if_empty('lkp_status', INITIAL_STATUS, ['name', 'sort_order'])
        insert_data_if_empty('lkp_priority', INITIAL_PRIORITY, ['name', 'sort_order'])
        insert_data_if_empty('lkp_stage', INITIAL_STAGE, ['name', 'sort_order'])
        insert_data_if_empty('lkp_environment', INITIAL_ENVIRONMENT, ['name', 'status'])
        insert_data_if_empty('categories', INITIAL_CATEGORIES, ['cat_id', 'name', 'status'])
        insert_data_if_empty('projects', INITIAL_PROJECTS, ['prj_id', 'name', 'description', 'status', 'start_date', 'end_date'])
        insert_data_if_empty('subcategories', INITIAL_SUBCATEGORIES, ['scat_id', 'name', 'status', 'category_id'])
        insert_data_if_empty('column_settings', INITIAL_COLUMN_SETTINGS, 
                           ['column_name', 'display_name', 'column_type', 'is_visible', 'is_default', 'is_locked', 'is_filterable', 'sort_order'])

        conn.commit()
        
        if not db_exists:
            print("✅ Database initialized successfully!")
        else:
            print("✅ Database schema verified.")
            
        conn.close()
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        if conn:
            conn.rollback()
            conn.close()
        raise

if __name__ == '__main__':
    init_db()

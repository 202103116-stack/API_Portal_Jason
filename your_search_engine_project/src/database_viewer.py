import sqlite3
import os

DATABASE_NAME = 'search_data.db'
DATABASE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    '..',
    'data',
    DATABASE_NAME
)

def get_table_names(cursor):
    """데이터베이스 내 모든 테이블 이름을 가져옵니다."""
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    return [row[0] for row in cursor.fetchall()]

def print_table_data(cursor, table_name, limit=5):
    """지정된 테이블의 데이터를 출력합니다."""
    print(f"\n--- Table: {table_name} ---")
    try:
        cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit}")
        rows = cursor.fetchall()

        if not rows:
            print(f"No data found in '{table_name}'.")
            return

        # 컬럼 이름 출력
        column_names = [description[0] for description in cursor.description]
        print(" | ".join(column_names))
        print("-" * (sum(len(c) for c in column_names) + 3 * (len(column_names) - 1)))

        # 데이터 출력
        for row in rows:
            print(" | ".join(str(item) for item in row))
    except sqlite3.OperationalError as e:
        print(f"Error accessing table '{table_name}': {e}")

def main():
    data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data'))
    
    print(f"--- Debug Information ---")
    print(f"Script is looking for the data directory at: {data_dir}")
    try:
        print(f"Contents of data directory: {os.listdir(data_dir)}")
    except FileNotFoundError:
        print("Data directory not found.")
    print(f"-------------------------")

    if not os.path.exists(DATABASE_PATH):
        print(f"Error: Database file not found at {DATABASE_PATH}")
        print(f"Please ensure '{DATABASE_NAME}' is in the 'data' directory.")
        return

    conn = None
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        print(f"Successfully connected to database: {DATABASE_PATH}")

        # 모든 테이블 이름 출력
        all_tables = get_table_names(cursor)
        print(f"\nAvailable tables: {', '.join(all_tables)}")

        # 특정 테이블 데이터 출력 (PM이 언급한 테이블 위주로)
        tables_to_display = ['blog', 'topic', 'hufspress']
        for table in tables_to_display:
            if table in all_tables:
                print_table_data(cursor, table)
            else:
                print(f"\nWarning: Table '{table}' not found in the database.")

    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
    finally:
        if conn:
            conn.close()
            print("\nDatabase connection closed.")

if __name__ == "__main__":
    main()

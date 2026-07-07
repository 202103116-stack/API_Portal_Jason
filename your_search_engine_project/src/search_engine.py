import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'search_data.db')

def search_blog_posts(query):
    """
    Legacy function to search blog posts. Now delegates to search_all_tables.
    """
    return search_all_tables(query)

def search_all_tables(query):
    conn = None
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        search_term = f"%{query}%"

        # Using UNION ALL to search across multiple tables in one go
        # Ensure all SELECT statements have the same number of columns with compatible types
        sql_query = """
        SELECT 'blog' as source, title, content, NULL as extra_info FROM blog WHERE title LIKE ? OR content LIKE ?
        UNION ALL
        SELECT 'hufspress' as source, title, content, '(카테고리: ' || category || ', 작성일: ' || date || ')' as extra_info FROM hufspress WHERE title LIKE ? OR content LIKE ?
        UNION ALL
        SELECT 'topic' as source, name as title, '해시태그와 관련된 블로그 글을 찾아보세요.' as content, NULL as extra_info FROM topic WHERE name LIKE ?
        """
        
        # Parameters for each part of the UNION query
        # There are 3 SELECT statements, each requiring 2 parameters for title and content LIKE clauses,
        # except topic which only has 1 LIKE clause for name.
        # So it's 2 for blog, 2 for hufspress, 1 for topic. Total 5 parameters.
        params = (search_term, search_term, search_term, search_term, search_term)
        cursor.execute(sql_query, params)
        
        results = cursor.fetchall()
        return results

    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return []
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    print("Welcome to the Integrated Search Engine!")
    while True:
        search_query = input("Enter your search query (or 'exit' to quit): ").strip()
        if search_query.lower() == 'exit':
            print("Exiting search engine. Goodbye!")
            break

        if not search_query:
            print("Please enter a non-empty search query.")
            continue

        print(f"Searching for '{search_query}'...")
        results = search_all_tables(search_query)

        if results:
            print(f"Found {len(results)} matching result(s):")
            for i, (source, title, content, extra_info) in enumerate(results):
                print(f"--- Result {i+1} ---")
                
                if source == 'blog':
                    print("Source: 블로그 글")
                    print(f"Title: {title}")
                    print(f"Content: {content[:150]}...")
                elif source == 'hufspress':
                    print("Source: 외대학보")
                    print(f"Title: {title}")
                    if extra_info:
                        print(f"Info: {extra_info}")
                    print(f"Content: {content[:150]}...")
                elif source == 'topic':
                    print("Source: 해시태그")
                    print(f"Tag: #{title}")
                    print(f"Description: {content}")
                
                print("-" * 20)
        else:
            print("No matching posts found.")
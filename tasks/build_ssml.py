import os
import psycopg2
from error_handlers import handle_errors

DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = os.getenv('DB_NAME')
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')

@handle_errors
def handler(event, context):
    """Build SSML from translated text using glossary terms from PostgreSQL."""
    text = event.get('translated_text', '')
    # Connect to PostgreSQL
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
                             user=DB_USER, password=DB_PASSWORD)
    cur = conn.cursor()
    # Fetch glossary terms: expects table glossary(term, ssml_tag)
    cur.execute("SELECT term, ssml_tag FROM glossary WHERE language = %s", (event.get('target_language'),))
    glossary = dict(cur.fetchall())
    cur.close()
    conn.close()

    # Replace terms with SSML tags
    ssml = '<speak>'
    words = text.split(' ')
    for w in words:
        tag = glossary.get(w.lower())
        if tag:
            ssml += f'<{tag}>{w}</{tag}> '
        else:
            ssml += w + ' '
    ssml += '</speak>'

    return {**event, 'ssml': ssml.strip()}

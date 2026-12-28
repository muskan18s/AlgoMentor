from database.db import get_connection

conn = get_connection()

index_name = "sqlite_autoindex_interview_responses_1"

result = conn.execute(
    "PRAGMA index_info(" + index_name + ")"
).fetchall()

print("Existing index columns:")

for row in result:
    print(dict(row))

conn.close()
from services.database_indexes import (
    create_database_indexes,
    get_database_indexes,
)

created = create_database_indexes()

print("Indexes created:")
for name in created:
    print("-", name)

print("\nCurrent indexes:")
for index in get_database_indexes():
    print(index)
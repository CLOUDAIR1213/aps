from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Test basic database connection
DATABASE_URL = "sqlite:///./aps.db"
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

try:
    with SessionLocal() as db:
        # Test simple query
        result = db.execute(text("SELECT COUNT(*) FROM orders"))
        count = result.scalar()
        print(f"Orders count: {count}")

        # Test insert without commit
        test_data = {"name": "test", "customer": "test", "priority": 1}
        print(f"Test data: {test_data}")
        print("Database connection OK")

except Exception as e:
    print(f"Database error: {e}")
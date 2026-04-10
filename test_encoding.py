from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Test with aiosqlite
try:
    engine = create_engine("sqlite+aiosqlite:///./aps.db", echo=False)
    print("Testing aiosqlite connection...")

    with engine.connect() as conn:
        result = conn.execute(text("SELECT name FROM orders LIMIT 1"))
        name = result.scalar()
        print(f"Order name from aiosqlite: {repr(name)}")

except Exception as e:
    print(f"aiosqlite error: {e}")

# Test with regular sqlite
try:
    engine2 = create_engine("sqlite:///./aps.db", echo=False)
    print("\nTesting regular sqlite connection...")

    with engine2.connect() as conn:
        result = conn.execute(text("SELECT name FROM orders LIMIT 1"))
        name = result.scalar()
        print(f"Order name from sqlite: {repr(name)}")

except Exception as e:
    print(f"sqlite error: {e}")
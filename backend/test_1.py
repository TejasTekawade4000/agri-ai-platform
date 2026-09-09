from datetime import datetime

from app.db.session import SessionLocal
from app.services.packet_processor import PacketProcessor

# Create database session
db = SessionLocal()

# Create processor
processor = PacketProcessor(db)

# Same timestamp
ts = datetime.now()

print("FIRST CALL")
result = processor.process_imei(
    "123456789",
    ts
)
print(result)

print("\nSECOND CALL")
result = processor.process_imei(
    "123456789",
    ts
)
print(result)

db.close()
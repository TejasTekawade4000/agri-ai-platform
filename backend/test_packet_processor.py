from app.db.session import SessionLocal

from app.services.packet_processor import PacketProcessor

db = SessionLocal()

processor = PacketProcessor(db)

result = processor.process_device(1)

print(result)
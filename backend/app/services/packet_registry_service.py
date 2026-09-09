from sqlalchemy.orm import Session

from app.models.processed_packet import ProcessedPacket


class PacketRegistryService:

    def __init__(
        self,
        db: Session
    ):
        self.db = db

    # ==========================================
    # CHECK
    # ==========================================

    def is_processed(

        self,

        device_id: int,

        packet_timestamp
    ):

        packet = (

            self.db.query(
                ProcessedPacket
            )

            .filter(

                ProcessedPacket.device_id == device_id,

                ProcessedPacket.packet_timestamp == packet_timestamp

            )

            .first()

        )

        return packet is not None

    # ==========================================
    # REGISTER
    # ==========================================

    def register(

        self,

        device_id: int,

        packet_timestamp
    ):

        packet = ProcessedPacket(

            device_id=device_id,

            packet_timestamp=packet_timestamp

        )

        self.db.add(packet)

        self.db.commit()

        self.db.refresh(packet)

        return packet
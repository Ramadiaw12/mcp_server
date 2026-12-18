
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    ForeignKey,
    func,
    Index,
)
from sqlalchemy.orm import relationship

from config.database import Base


class Warranty(Base):
    __tablename__ = "warranties"

    id = Column(Integer, primary_key=True, index=True)

    equipment_id = Column(
        Integer,
        ForeignKey("equipment.id", ondelete="CASCADE"),
        nullable=False,
    )

    reference = Column(String(100), nullable=True)
    warranty_type = Column(String(100), nullable=False)

    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    terms = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    equipment = relationship(
        "Equipment",
        back_populates="warranties",
    )

    __table_args__ = (
        Index("ix_warranties_equipment_id", "equipment_id"),
        Index("ix_warranties_dates", "start_date", "end_date"),
    )

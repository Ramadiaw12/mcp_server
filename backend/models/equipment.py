# Modèle de données pour les équipements et leurs informations associées. Il définit la structure de la table "equipment" dans la base de données, avec des colonnes pour le numéro de série, la marque, le modèle, le type de produit et la date de création. Il inclut également une relation avec les garanties associées à chaque équipement.
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Index,
    func,
)
from sqlalchemy.orm import relationship

from config.database import Base

# Classe représentant un équipement électronique dans la base de données. Elle contient des informations telles que le numéro de série, la marque, le modèle et le type de produit. Elle est liée aux garanties associées à chaque équipement.
class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True, index=True)

    serial_number = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )

    brand = Column(String(100), nullable=False)
    model = Column(String(150), nullable=False)
    product_type = Column(String(100), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    warranties = relationship(
        "Warranty",
        back_populates="equipment",
    )

    __table_args__ = (
        Index("ix_equipment_brand_model", "brand", "model"),
    )

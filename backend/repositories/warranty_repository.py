
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from config.database import SessionLocal
from models.equipment import Equipment


class WarrantyRepository:
    """Accès en lecture aux équipements et à leurs garanties."""

    def get_by_serial_number(self, serial_number: str):
        with SessionLocal() as db:
            statement = (
                select(Equipment)
                .options(joinedload(Equipment.warranties))
                .where(Equipment.serial_number == serial_number.strip())
            )

            equipment = db.execute(statement).unique().scalar_one_or_none()

            if equipment is None:
                return None

            today = date.today()

            warranties = []

            for warranty in equipment.warranties:
                if today < warranty.start_date:
                    status = "not_started"
                elif today > warranty.end_date:
                    status = "expired"
                else:
                    status = "valid"

                warranties.append({
                    "reference": warranty.reference,
                    "warranty_type": warranty.warranty_type,
                    "start_date": warranty.start_date.isoformat(),
                    "end_date": warranty.end_date.isoformat(),
                    "status": status,
                    "terms": warranty.terms,
                })

            return {
                "serial_number": equipment.serial_number,
                "brand": equipment.brand,
                "model": equipment.model,
                "product_type": equipment.product_type,
                "warranties": warranties,
            }

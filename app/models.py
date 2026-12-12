from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class CelestialBody(Base):
    __tablename__ = "celestial_bodies"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    mu_km3_s2: Mapped[float]
    radius_km: Mapped[float]
    rotation_period_s: Mapped[float]
    j2: Mapped[float] = mapped_column(Float, default=0)
    atmosphere_height_km: Mapped[float] = mapped_column(Float, default=0)
    soi_radius_km: Mapped[float | None]

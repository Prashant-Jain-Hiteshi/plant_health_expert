from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class WeatherEvent(Base):
    __tablename__ = "weather_events"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign keys
    locationId = Column("location_id", Integer, ForeignKey("locations.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # Event details
    eventType = Column("event_type", String(100), nullable=False)
    eventDate = Column("event_date", DateTime(timezone=True), nullable=False)
    duration = Column(Integer, nullable=True)  # Duration in minutes
    description = Column(String(2000), nullable=True)
    
    # Weather measurements (using Decimal precision as in Prisma schema)
    temperature = Column(Numeric(5, 2), nullable=True)  # Temperature in Celsius
    humidity = Column(Numeric(5, 2), nullable=True)     # Humidity percentage
    windSpeed = Column("wind_speed", Numeric(5, 2), nullable=True)  # Wind speed in km/h
    rainfall = Column(Numeric(8, 2), nullable=True)     # Rainfall in mm
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    location = relationship("Location", back_populates="weatherEvents")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_weather_events_location', 'location_id'),
        Index('idx_weather_events_date', 'event_date'),
        Index('idx_weather_events_tenant', 'tenant_id'),
        Index('idx_weather_events_type', 'event_type'),
    )
    
    def __repr__(self):
        return f"<WeatherEvent(id={self.id}, eventType='{self.eventType}', eventDate={self.eventDate})>"

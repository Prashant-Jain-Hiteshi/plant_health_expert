from sqlalchemy import Column, Integer, String, DateTime, func, Index
from sqlalchemy.orm import relationship
from app.database import Base


class ResearchStudy(Base):
    __tablename__ = "research_studies"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Core fields
    studyName = Column("study_name", String(200), nullable=False, unique=True)
    studyType = Column("study_type", String(100), nullable=True)
    objective = Column(String(2000), nullable=True)
    startDate = Column("start_date", DateTime(timezone=True), nullable=False)
    endDate = Column("end_date", DateTime(timezone=True), nullable=True)
    principalInvestigator = Column("principal_investigator", String(200), nullable=True)
    status = Column(String(50), nullable=True)
    description = Column(String(2000), nullable=True)
    
    # Timestamps
    createdAt = Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False)
    updatedAt = Column("updated_at", DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Multi-tenancy support
    tenant_id = Column(String(36), nullable=False, index=True)
    
    # Relationships
    participants = relationship("StudyParticipant", back_populates="researchStudy", cascade="all, delete-orphan")
    findings = relationship("ResearchFinding", back_populates="researchStudy", cascade="all, delete-orphan")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_research_studies_tenant_name', 'tenant_id', 'study_name'),
        Index('idx_research_studies_status', 'status'),
        Index('idx_research_studies_start_date', 'start_date'),
        Index('idx_research_studies_investigator', 'principal_investigator'),
    )
    
    def __repr__(self):
        return f"<ResearchStudy(id={self.id}, studyName='{self.studyName}', status='{self.status}')>"

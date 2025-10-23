from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from decimal import Decimal
from uuid import UUID


# ==================== ALERT THRESHOLD SCHEMAS ====================

class AlertThresholdBase(BaseModel):
    environmentalFactorId: Optional[int] = None
    thresholdType: str = Field(..., min_length=1, max_length=100)
    minValue: Optional[Decimal] = None
    maxValue: Optional[Decimal] = None
    severity: str = Field(..., min_length=1, max_length=50)
    notificationMessage: Optional[str] = Field(None, max_length=500)
    isActive: Optional[bool] = True

class CreateAlertThresholdDto(AlertThresholdBase):
    pass

class UpdateAlertThresholdDto(BaseModel):
    environmentalFactorId: Optional[int] = None
    thresholdType: Optional[str] = Field(None, min_length=1, max_length=100)
    minValue: Optional[Decimal] = None
    maxValue: Optional[Decimal] = None
    severity: Optional[str] = Field(None, min_length=1, max_length=50)
    notificationMessage: Optional[str] = Field(None, max_length=500)
    isActive: Optional[bool] = None

class AlertThresholdCount(BaseModel):
    generatedAlerts: int = 0

class AlertThresholdResponse(BaseModel):
    id: int
    environmentalFactorId: Optional[int] = None
    thresholdType: str
    minValue: Optional[Decimal] = None
    maxValue: Optional[Decimal] = None
    severity: str
    notificationMessage: Optional[str] = None
    isActive: bool
    createdAt: datetime
    updatedAt: datetime
    environmentalFactor: Optional[dict] = None  # Will contain basic factor info
    _count: Optional[AlertThresholdCount] = None
    
    class Config:
        from_attributes = True


# ==================== GENERATED ALERT SCHEMAS ====================

class GeneratedAlertBase(BaseModel):
    alertThresholdId: Optional[int] = None
    alertType: str = Field(..., min_length=1, max_length=100)
    severity: str = Field(..., min_length=1, max_length=50)
    message: str = Field(..., min_length=1, max_length=1000)
    relatedEntityType: Optional[str] = Field(None, max_length=100)
    relatedEntityId: Optional[int] = None

class CreateGeneratedAlertDto(GeneratedAlertBase):
    pass

class AcknowledgeAlertDto(BaseModel):
    notes: Optional[str] = Field(None, max_length=2000)

class ResolveAlertDto(BaseModel):
    notes: Optional[str] = Field(None, max_length=2000)

class GeneratedAlertResponse(BaseModel):
    id: int
    alertThresholdId: Optional[int] = None
    alertType: str
    severity: str
    message: str
    relatedEntityType: Optional[str] = None
    relatedEntityId: Optional[int] = None
    triggeredAt: datetime
    status: str
    acknowledgedBy: Optional[UUID] = None
    acknowledgedAt: Optional[datetime] = None
    resolvedAt: Optional[datetime] = None
    notes: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime
    alertThreshold: Optional[dict] = None  # Will contain basic threshold info
    acknowledgedByUser: Optional[dict] = None  # Will contain basic user info
    
    class Config:
        from_attributes = True


# ==================== PAGINATED RESPONSES ====================

class AlertThresholdPaginatedResponse(BaseModel):
    data: List[AlertThresholdResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int

class GeneratedAlertPaginatedResponse(BaseModel):
    data: List[GeneratedAlertResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int


# ==================== SPECIALIZED RESPONSE SCHEMAS ====================

class AlertThresholdWithDetailsResponse(AlertThresholdResponse):
    environmentalFactor: Optional[dict] = None
    generatedAlerts: List[GeneratedAlertResponse] = []

class GeneratedAlertWithDetailsResponse(GeneratedAlertResponse):
    alertThreshold: Optional[AlertThresholdResponse] = None
    acknowledgedByUser: Optional[dict] = None

class AlertStatisticsResponse(BaseModel):
    open: int = 0
    acknowledged: int = 0
    resolved: int = 0
    total: int = 0
    bySeverity: Dict[str, int] = {}  # e.g., {"high": 5, "medium": 3, "low": 2}
    
    class Config:
        from_attributes = True

class AlertDashboardResponse(BaseModel):
    totalThresholds: int
    activeThresholds: int
    inactiveThresholds: int
    recentAlerts: List[GeneratedAlertResponse] = []
    alertStats: AlertStatisticsResponse
    criticalAlerts: List[GeneratedAlertResponse] = []
    
    class Config:
        from_attributes = True

class ThresholdValidationResponse(BaseModel):
    isValid: bool
    errors: List[str] = []
    warnings: List[str] = []
    
class AlertTrendResponse(BaseModel):
    date: str  # ISO date string
    count: int
    severity: str
    
class AlertSummaryResponse(BaseModel):
    totalAlerts: int
    alertsByStatus: Dict[str, int] = {}
    alertsBySeverity: Dict[str, int] = {}
    alertsByType: Dict[str, int] = {}
    recentTrends: List[AlertTrendResponse] = []
    
    class Config:
        from_attributes = True

"""
Enterprise Telemetry Data Schemas
=================================
Pydantic schemas for input validation and serialized enterprise telemetry records.
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class EnterpriseRecordInput(BaseModel):
    timestamp: Optional[datetime] = Field(default_factory=datetime.utcnow, description="Record timestamp")
    transaction_amount: float = Field(default=120.0, ge=0.0, description="Transaction monetary value ($)")
    transaction_frequency: int = Field(default=2, ge=0, description="Transaction frequency (txn/min)")
    response_time: float = Field(default=95.0, ge=0.0, description="Application latency (ms)")
    cpu_utilization: float = Field(default=35.0, ge=0.0, le=100.0, description="Host CPU utilization (%)")
    memory_utilization: float = Field(default=48.0, ge=0.0, le=100.0, description="Host Memory utilization (%)")
    error_rate: float = Field(default=0.4, ge=0.0, le=100.0, description="Service error rate (%)")
    login_count: int = Field(default=3, ge=0, description="User login attempts (logins/min)")
    request_volume: int = Field(default=180, ge=0, description="Incoming HTTP requests (req/min)")
    network_volume: float = Field(default=900.0, ge=0.0, description="Network throughput (KB/s)")
    service: Optional[str] = Field(default="payment-gateway", description="Microservice identifier")
    status_code: Optional[int] = Field(default=200, description="HTTP status code")

    model_config = {
        "json_schema_extra": {
            "example": {
                "transaction_amount": 4500.0,
                "transaction_frequency": 12,
                "response_time": 950.0,
                "cpu_utilization": 94.5,
                "memory_utilization": 89.0,
                "error_rate": 18.5,
                "login_count": 45,
                "request_volume": 2800,
                "network_volume": 12500.0,
                "service": "payment-gateway",
                "status_code": 500
            }
        }
    }

class EnterpriseRecordResponse(EnterpriseRecordInput):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime

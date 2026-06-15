from pydantic import BaseModel


class DashboardOverview(BaseModel):
    total_tickets: int
    auto_resolved: int
    auto_resolution_rate: float
    time_saved_hours: float
    efficiency_gain_pct: float
    pending_queue: int


class CategoryDistribution(BaseModel):
    category: str
    count: int
    percentage: float


class ComplexityDistribution(BaseModel):
    complexity: str
    count: int
    percentage: float


class TrendDataPoint(BaseModel):
    date: str
    total: int
    auto_resolved: int
    auto_rate: float


class RepeatRateItem(BaseModel):
    category: str
    repeat_count: int
    repeat_rate: float

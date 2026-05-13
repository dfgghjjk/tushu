from pydantic import BaseModel


class MonthlySummaryRow(BaseModel):
    employee_id: int
    employee_no: str
    name: str
    total: int
    late_count: int
    early_count: int
    on_time_count: int

from datetime import date

from pydantic import BaseModel, Field, model_validator


class ApplyLeaveRequest(BaseModel):
    emp_id: str = Field(min_length=3, max_length=20)
    leave_type: str = Field(pattern="^(annual|sick|personal)$")
    start_date: date
    end_date: date
    reason: str = Field(min_length=3, max_length=1000)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        if self.start_date < date.today():
            raise ValueError("Leave cannot be requested for a past date")
        return self


class EscalationRequest(BaseModel):
    emp_id: str = Field(min_length=3, max_length=20)
    category: str = Field(pattern="^(HR|IT|TRAVEL|PAYROLL|OTHER)$")
    priority: str = Field(default="normal", pattern="^(low|normal|high|urgent)$")
    summary: str = Field(min_length=5, max_length=500)
    transcript: str = Field(min_length=1, max_length=20000)

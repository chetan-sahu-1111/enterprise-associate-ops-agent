from datetime import timedelta
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Employee, EscalationTicket, LeaveBalance, LeaveRequest
from app.schemas import ApplyLeaveRequest, EscalationRequest

app = FastAPI(
    title="Associate AI — Mock HRIS / ITSM API",
    version="0.1.0",
    description="Synthetic local-only APIs. Authentication and RBAC are intentionally deferred to Phase 5.",
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "mock-hris-itsm"}


@app.get("/api/hris/employee/{emp_id}")
def get_employee(emp_id: str, db: Annotated[Session, Depends(get_db)]):
    employee = db.get(Employee, emp_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {
        "emp_id": employee.emp_id,
        "full_name": employee.full_name,
        "email": employee.email,
        "country": employee.country,
        "city": employee.city,
        "grade": employee.grade,
        "department": employee.department,
        "role": employee.role,
    }


@app.get("/api/hris/leave-balance/{emp_id}")
def get_leave_balance(emp_id: str, db: Annotated[Session, Depends(get_db)]):
    employee = db.get(Employee, emp_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    balances = db.scalars(
        select(LeaveBalance)
        .where(LeaveBalance.emp_id == emp_id)
        .order_by(LeaveBalance.leave_type)
    ).all()
    return {
        "emp_id": emp_id,
        "employee_name": employee.full_name,
        "balances": [
            {
                "leave_type": b.leave_type,
                "entitled_days": b.entitled_days,
                "used_days": b.used_days,
                "available_days": b.entitled_days - b.used_days,
            }
            for b in balances
        ],
    }


@app.post("/api/hris/apply-leave", status_code=201)
def apply_leave(payload: ApplyLeaveRequest, db: Annotated[Session, Depends(get_db)]):
    employee = db.get(Employee, payload.emp_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Simple weekday calculation for the mock. Regional holidays are handled in a later iteration.
    days = sum(
        1
        for offset in range((payload.end_date - payload.start_date).days + 1)
        if (payload.start_date + timedelta(days=offset)).weekday() < 5
    )
    if days < 1:
        raise HTTPException(
            status_code=422, detail="Requested period contains no weekdays"
        )

    balance = db.scalar(
        select(LeaveBalance)
        .where(
            LeaveBalance.emp_id == payload.emp_id,
            LeaveBalance.leave_type == payload.leave_type,
        )
        .with_for_update()
    )
    if not balance:
        raise HTTPException(
            status_code=404, detail="Leave balance not configured for this leave type"
        )
    available = balance.entitled_days - balance.used_days
    if days > available:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Insufficient leave balance",
                "available_days": available,
                "requested_days": days,
            },
        )

    request = LeaveRequest(
        emp_id=payload.emp_id,
        leave_type=payload.leave_type,
        start_date=payload.start_date,
        end_date=payload.end_date,
        requested_days=days,
        reason=payload.reason,
        status="SUBMITTED",
    )
    db.add(request)
    db.commit()
    db.refresh(request)
    return {
        "request_id": request.request_id,
        "emp_id": request.emp_id,
        "requested_days": request.requested_days,
        "status": request.status,
        "message": "Leave request submitted for manager review; balance is not deducted until approval.",
    }


@app.post("/api/tickets/escalate", status_code=201)
def escalate_ticket(
    payload: EscalationRequest, db: Annotated[Session, Depends(get_db)]
):
    if not db.get(Employee, payload.emp_id):
        raise HTTPException(status_code=404, detail="Employee not found")
    ticket = EscalationTicket(
        emp_id=payload.emp_id,
        category=payload.category,
        priority=payload.priority,
        summary=payload.summary,
        transcript=payload.transcript,
        status="OPEN",
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return {
        "ticket_id": ticket.ticket_id,
        "emp_id": ticket.emp_id,
        "status": ticket.status,
        "message": "Escalation recorded in the local mock ticket system.",
    }

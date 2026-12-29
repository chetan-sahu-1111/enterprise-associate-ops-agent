from datetime import date

from faker import Faker
from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import Employee, Holiday, LeaveBalance, TravelRate

fake = Faker()

DEMO_EMPLOYEES = [
    {
        "emp_id": "IND1001",
        "full_name": "Aarav Sharma",
        "email": "aarav.sharma@example.test",
        "country": "IN",
        "city": "Pune",
        "grade": "C1",
        "department": "Engineering",
        "role": "Associate",
    },
    {
        "emp_id": "IND1002",
        "full_name": "Ananya Iyer",
        "email": "ananya.iyer@example.test",
        "country": "IN",
        "city": "Bengaluru",
        "grade": "C2",
        "department": "Human Resources",
        "role": "Senior Associate",
    },
    {
        "emp_id": "USA1001",
        "full_name": "Noah Miller",
        "email": "noah.miller@example.test",
        "country": "US",
        "city": "Austin",
        "grade": "C1",
        "department": "Engineering",
        "role": "Associate",
    },
    {
        "emp_id": "USA1002",
        "full_name": "Olivia Davis",
        "email": "olivia.davis@example.test",
        "country": "US",
        "city": "New York",
        "grade": "Manager",
        "department": "Finance",
        "role": "Manager",
    },
]

HOLIDAYS = [
    ("IN", "Pune", date(2026, 1, 26), "Republic Day"),
    ("IN", "Pune", date(2026, 8, 15), "Independence Day"),
    ("IN", "Bengaluru", date(2026, 10, 2), "Gandhi Jayanti"),
    ("US", "Austin", date(2026, 7, 4), "Independence Day"),
    ("US", "New York", date(2026, 11, 26), "Thanksgiving Day"),
]

RATES = [
    ("IN", "Pune", "lodging", "INR", 6000, "C1"),
    ("IN", "Pune", "lodging", "INR", 8500, "C2"),
    ("IN", "Pune", "lodging", "INR", 11000, "Manager"),
    ("IN", "Pune", "meals", "INR", 1800, "ALL"),
    ("US", "Austin", "lodging", "USD", 180, "C1"),
    ("US", "Austin", "lodging", "USD", 240, "Manager"),
    ("US", "Austin", "meals", "USD", 65, "ALL"),
]


def main():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        employees = list(DEMO_EMPLOYEES)
        for i in range(20):
            country = "IN" if i % 2 == 0 else "US"
            city = fake.random_element(
                ["Pune", "Bengaluru"] if country == "IN" else ["Austin", "New York"]
            )
            emp_id = f"{country}F{i + 1:04d}"
            employees.append(
                {
                    "emp_id": emp_id,
                    "full_name": fake.name(),
                    "email": f"synthetic.{emp_id.lower()}@example.test",
                    "country": country,
                    "city": city,
                    "grade": fake.random_element(["C1", "C2", "Manager"]),
                    "department": fake.random_element(
                        [
                            "Engineering",
                            "Human Resources",
                            "Finance",
                            "IT",
                            "Operations",
                        ]
                    ),
                    "role": fake.random_element(
                        [
                            "Associate",
                            "Senior Associate",
                            "Manager",
                        ]
                    ),
                }
            )

        for item in employees:
            obj = db.get(Employee, item["emp_id"])
            if obj is None:
                db.add(Employee(**item))
                db.flush()
                for leave_type, entitlement in [
                    ("annual", 20),
                    ("sick", 10),
                    ("personal", 5),
                ]:
                    db.add(
                        LeaveBalance(
                            emp_id=item["emp_id"],
                            leave_type=leave_type,
                            entitled_days=entitlement,
                            used_days=fake.random_int(0, min(3, entitlement)),
                        )
                    )
            else:
                for key, value in item.items():
                    setattr(obj, key, value)

        db.flush()
        for country, city, holiday_date, name in HOLIDAYS:
            exists = db.scalar(
                select(Holiday).where(
                    Holiday.country == country,
                    Holiday.city == city,
                    Holiday.holiday_date == holiday_date,
                )
            )
            if not exists:
                db.add(
                    Holiday(
                        country=country, city=city, holiday_date=holiday_date, name=name
                    )
                )

        for country, city, expense_type, currency, amount, grade in RATES:
            exists = db.scalar(
                select(TravelRate).where(
                    TravelRate.country == country,
                    TravelRate.city == city,
                    TravelRate.expense_type == expense_type,
                    TravelRate.grade_scope == grade,
                )
            )
            if not exists:
                db.add(
                    TravelRate(
                        country=country,
                        city=city,
                        expense_type=expense_type,
                        currency=currency,
                        daily_limit=amount,
                        grade_scope=grade,
                    )
                )
        db.commit()
        print(
            f"Seed complete. Demo IDs: IND1001, IND1002, USA1001, USA1002. Total employee rows: {len(employees)}"
        )


if __name__ == "__main__":
    main()

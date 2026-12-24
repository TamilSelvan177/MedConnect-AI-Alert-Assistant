
from datetime import date
from sqlalchemy.orm import Session

from database.connection import Base, engine, SessionLocal
from database.models import Account, Doctor, Brand, Alert, Evidence


def seed_database():

    # Create tables if they do not exist
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()

    try:
        # Clear existing data to avoid duplicate records
        db.query(Evidence).delete()
        db.query(Alert).delete()
        db.query(Doctor).delete()
        db.query(Brand).delete()
        db.query(Account).delete()

        # --------------------------------
        # 1. ACCOUNTS
        # --------------------------------

        accounts = [
            Account(
                account_name="Apollo Hospital",
                account_type="Hospital",
                location="Chennai"
            ),
            Account(
                account_name="Fortis Hospital",
                account_type="Hospital",
                location="Bengaluru"
            ),
            Account(
                account_name="City Care Clinic",
                account_type="Clinic",
                location="Coimbatore"
            )
        ]

        db.add_all(accounts)
        db.flush()

        # --------------------------------
        # 2. DOCTORS
        # --------------------------------

        doctors = [
            Doctor(
                doctor_name="Dr. Arun Kumar",
                specialization="Cardiology",
                email="arun@example.com",
                phone="9000000001",
                account_id=accounts[0].id
            ),
            Doctor(
                doctor_name="Dr. Priya Sharma",
                specialization="General Medicine",
                email="priya@example.com",
                phone="9000000002",
                account_id=accounts[0].id
            ),
            Doctor(
                doctor_name="Dr. Rahul Verma",
                specialization="Cardiology",
                email="rahul@example.com",
                phone="9000000003",
                account_id=accounts[1].id
            ),
            Doctor(
                doctor_name="Dr. Sneha Reddy",
                specialization="Endocrinology",
                email="sneha@example.com",
                phone="9000000004",
                account_id=accounts[1].id
            ),
            Doctor(
                doctor_name="Dr. Karthik Raj",
                specialization="General Medicine",
                email="karthik@example.com",
                phone="9000000005",
                account_id=accounts[2].id
            )
        ]

        db.add_all(doctors)
        db.flush()

        # --------------------------------
        # 3. BRANDS
        # --------------------------------

        brands = [
            Brand(
                brand_name="CardioPlus",
                category="Cardiovascular"
            ),
            Brand(
                brand_name="GlucoCare",
                category="Diabetes Care"
            ),
            Brand(
                brand_name="HealthPro",
                category="General Medicine"
            )
        ]

        db.add_all(brands)
        db.flush()

        # --------------------------------
        # 4. ALERTS
        # --------------------------------

        alerts = [
            Alert(
                alert_code="ALT-1001",
                alert_type="Prescription Decline",
                description="Recent prescription activity has decreased.",
                doctor_id=doctors[0].id,
                brand_id=brands[0].id,
                alert_date=date(2026, 12, 22)
            ),
            Alert(
                alert_code="ALT-1002",
                alert_type="Barriers",
                description="Potential product adoption barriers detected.",
                doctor_id=doctors[1].id,
                brand_id=brands[1].id,
                alert_date=date(2026, 12, 21)
            ),
            Alert(
                alert_code="ALT-1003",
                alert_type="Predicted MCE",
                description="Potential future customer engagement risk.",
                doctor_id=doctors[2].id,
                brand_id=brands[0].id,
                alert_date=date(2026, 12, 20)
            ),
            Alert(
                alert_code="ALT-1004",
                alert_type="Prescription Decline",
                description="Prescription activity requires review.",
                doctor_id=doctors[3].id,
                brand_id=brands[1].id,
                alert_date=date(2026, 12, 22)
            ),
            Alert(
                alert_code="ALT-1005",
                alert_type="Barriers",
                description="Possible product adoption challenges.",
                doctor_id=doctors[4].id,
                brand_id=brands[2].id,
                alert_date=date(2026, 12, 19)
            ),
            Alert(
                alert_code="ALT-1006",
                alert_type="Prescription Decline",
                description="Prescription activity has decreased.",
                doctor_id=doctors[0].id,
                brand_id=brands[2].id,
                alert_date=date(2026, 12, 18)
            ),
            Alert(
                alert_code="ALT-1007",
                alert_type="Predicted MCE",
                description="Customer engagement risk detected.",
                doctor_id=doctors[1].id,
                brand_id=brands[0].id,
                alert_date=date(2026, 12, 17)
            ),
            Alert(
                alert_code="ALT-1008",
                alert_type="Barriers",
                description="Potential barriers need investigation.",
                doctor_id=doctors[2].id,
                brand_id=brands[2].id,
                alert_date=date(2026, 12, 16)
            ),
            Alert(
                alert_code="ALT-1009",
                alert_type="Prescription Decline",
                description="Older records indicate a decline.",
                doctor_id=doctors[3].id,
                brand_id=brands[0].id,
                alert_date=date(2026, 12, 15)
            ),
            Alert(
                alert_code="ALT-1010",
                alert_type="Predicted MCE",
                description="Engagement pattern requires review.",
                doctor_id=doctors[4].id,
                brand_id=brands[1].id,
                alert_date=date(2026, 12, 14)
            )
        ]

        db.add_all(alerts)
        db.flush()

        # --------------------------------
        # 5. SUPPORTING EVIDENCE
        # --------------------------------

        evidence_records = [

            # ALT-1001: HIGH confidence
            Evidence(
                alert_id=alerts[0].id,
                evidence_type="Prescription Trend",
                description="Prescription activity decreased by 25% compared with the previous reporting period.",
                evidence_date=date(2026, 12, 20)
            ),
            Evidence(
                alert_id=alerts[0].id,
                evidence_type="Interaction Note",
                description="Recent CRM interaction recorded a discussion about product availability.",
                evidence_date=date(2026, 12, 21)
            ),

            # ALT-1002: MEDIUM confidence
            Evidence(
                alert_id=alerts[1].id,
                evidence_type="Interaction Note",
                description="A recent CRM note mentions a possible product availability concern.",
                evidence_date=date(2026, 12, 19)
            ),

            # ALT-1003: LOW confidence - no evidence
            # No supporting evidence intentionally added.

            # ALT-1004: HIGH confidence
            Evidence(
                alert_id=alerts[3].id,
                evidence_type="Prescription Trend",
                description="Prescription activity decreased by 18% in the latest reporting period.",
                evidence_date=date(2026, 12, 20)
            ),
            Evidence(
                alert_id=alerts[3].id,
                evidence_type="Interaction Note",
                description="Recent interaction records mention a follow-up discussion about the brand.",
                evidence_date=date(2026, 12, 21)
            ),

            # ALT-1005: MEDIUM confidence
            Evidence(
                alert_id=alerts[4].id,
                evidence_type="Interaction Note",
                description="One CRM record mentions a possible product awareness barrier.",
                evidence_date=date(2026, 12, 17)
            ),

            # ALT-1006: LOW confidence - outdated evidence
            Evidence(
                alert_id=alerts[5].id,
                evidence_type="Prescription Trend",
                description="Historical prescription activity decreased by 12%.",
                evidence_date=date(2026, 8, 1)
            ),

            # ALT-1007: HIGH confidence
            Evidence(
                alert_id=alerts[6].id,
                evidence_type="Interaction Note",
                description="Recent interaction records show fewer engagement activities.",
                evidence_date=date(2026, 12, 15)
            ),
            Evidence(
                alert_id=alerts[6].id,
                evidence_type="Engagement Trend",
                description="CRM engagement activity decreased compared with the previous period.",
                evidence_date=date(2026, 12, 16)
            ),

            # ALT-1008: MEDIUM confidence
            Evidence(
                alert_id=alerts[7].id,
                evidence_type="Interaction Note",
                description="A CRM note records a possible product information requirement.",
                evidence_date=date(2026, 12, 14)
            ),

            # ALT-1009: LOW confidence - outdated and conflicting
            Evidence(
                alert_id=alerts[8].id,
                evidence_type="Prescription Trend",
                description="Historical record indicates a prescription decline.",
                evidence_date=date(2026, 7, 15)
            ),
            Evidence(
                alert_id=alerts[8].id,
                evidence_type="Prescription Trend",
                description="Another historical record indicates prescription activity increased.",
                evidence_date=date(2026, 7, 20)
            )

            # ALT-1010: LOW confidence - no evidence
        ]

        db.add_all(evidence_records)

        db.commit()

        print("CRM database seeded successfully!")
        print("Accounts created:", len(accounts))
        print("Doctors created:", len(doctors))
        print("Brands created:", len(brands))
        print("Alerts created:", len(alerts))
        print("Evidence records created:", len(evidence_records))

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()


import streamlit as st

from database.connection import SessionLocal
from database.models import Doctor, Alert


def show_doctor_directory():

    st.title("Doctor Directory")
    st.caption("Healthcare Professional (HCP) Management")

    db = SessionLocal()

    try:
        doctors = db.query(Doctor).order_by(Doctor.doctor_name).all()

        if not doctors:
            st.info("No doctors found in the database.")
            return

        st.subheader(f"All Doctors ({len(doctors)})")

        search = st.text_input(
            "Search doctors",
            placeholder="Search by doctor name or specialization..."
        )

        filtered_doctors = [
            doctor for doctor in doctors
            if search.lower() in doctor.doctor_name.lower()
            or search.lower() in doctor.specialization.lower()
        ]

        if not filtered_doctors:
            st.warning("No matching doctors found.")
            return

        for doctor in filtered_doctors:

            alert_count = (
                db.query(Alert)
                .filter(Alert.doctor_id == doctor.id)
                .count()
            )

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.subheader(f"Dr. {doctor.doctor_name}")
                    st.write(f"**Specialization:** {doctor.specialization}")
                    st.write(
                        f"**Hospital / Account:** "
                        f"{doctor.account.account_name}"
                    )
                    st.write(
                        f"**Location:** {doctor.account.location}"
                    )
                    st.caption(f"CRM Alerts: {alert_count}")

                with col2:
                    st.write("")
                    if st.button(
                        "View Profile",
                        key=f"doctor_{doctor.id}",
                        use_container_width=True
                    ):
                        st.session_state["selected_doctor_id"] = doctor.id
                        st.session_state["page"] = "hcp_profile"
                        st.rerun()

    finally:
        db.close()


def show_hcp_profile():

    st.title("Doctor Profile")

    doctor_id = st.session_state.get("selected_doctor_id")

    if not doctor_id:
        st.warning("Please select a doctor from the directory.")
        return

    db = SessionLocal()

    try:
        doctor = db.query(Doctor).filter(
            Doctor.id == doctor_id
        ).first()

        if not doctor:
            st.error("Doctor not found.")
            return

        st.subheader(f"Dr. {doctor.doctor_name}")
        st.write(f"**Specialization:** {doctor.specialization}")
        st.write(f"**Email:** {doctor.email}")
        st.write(f"**Phone:** {doctor.phone}")
        st.write(f"**Account:** {doctor.account.account_name}")
        st.write(f"**Location:** {doctor.account.location}")

        st.divider()

        alerts = (
            db.query(Alert)
            .filter(Alert.doctor_id == doctor.id)
            .order_by(Alert.alert_date.desc())
            .all()
        )

        st.subheader("CRM Alert History")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Alerts", len(alerts))

        with col2:
            st.metric(
                "Open Alerts",
                sum(1 for alert in alerts if alert.status == "Open")
            )

        with col3:
            st.metric(
                "Completed",
                sum(1 for alert in alerts if alert.status == "Done")
            )

        for alert in alerts:
            with st.container(border=True):
                st.write(f"**{alert.alert_code}**")
                st.write(alert.alert_type)
                st.write(f"Brand: {alert.brand.brand_name}")
                st.write(f"Status: {alert.status}")

                if st.button(
                    "View Alert",
                    key=f"profile_alert_{alert.id}"
                ):
                    st.session_state["selected_alert_id"] = alert.id
                    st.session_state["page"] = "alert_panel"
                    st.rerun()

    finally:
        db.close()

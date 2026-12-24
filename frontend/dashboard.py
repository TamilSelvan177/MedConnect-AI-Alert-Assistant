
import streamlit as st

from database.connection import SessionLocal
from database.models import Alert, Doctor
from frontend.alert_panel import show_alert_panel


def show_dashboard():

    # PAGE HEADER
    st.title("Welcome to MedConnect")
    st.caption("Pharmaceutical CRM Intelligence Workspace")

    db = SessionLocal()

    try:

        # FETCH ALERTS
        alerts = (
            db.query(Alert)
            .order_by(Alert.alert_date.desc())
            .all()
        )

        # KPI CALCULATIONS
        total_alerts = len(alerts)

        open_alerts = sum(
            1 for alert in alerts
            if alert.status == "Open"
        )

        completed_alerts = sum(
            1 for alert in alerts
            if alert.status == "Done"
        )

        total_doctors = db.query(Doctor).count()

        # OVERVIEW
        st.markdown("### Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total CRM Alerts", total_alerts)

        with col2:
            st.metric("Open Alerts", open_alerts)

        with col3:
            st.metric("Completed Alerts", completed_alerts)

        with col4:
            st.metric("Total Doctors", total_doctors)

        st.divider()

        # ALERT MANAGEMENT
        st.markdown("### CRM Alert Management")

        st.caption(
            "Monitor customer engagement signals and review AI-powered insights."
        )

        # SEARCH AND FILTERS
        search_col, status_col, type_col = st.columns([2, 1, 1])

        with search_col:
            search = st.text_input(
                "Search alerts",
                placeholder="Search alert ID, doctor, account or brand..."
            )

        with status_col:
            status_filter = st.selectbox(
                "Alert Status",
                ["All", "Open", "Done"]
            )

        alert_types = sorted(set(
            alert.alert_type for alert in alerts
        ))

        with type_col:
            type_filter = st.selectbox(
                "Alert Type",
                ["All"] + alert_types
            )

        # FILTER ALERTS
        filtered_alerts = []

        for alert in alerts:

            searchable_text = " ".join([
                alert.alert_code or "",
                alert.alert_type or "",
                alert.doctor.doctor_name or "",
                alert.doctor.account.account_name or "",
                alert.brand.brand_name or ""
            ]).lower()

            if search.lower() not in searchable_text:
                continue

            if (
                status_filter != "All"
                and alert.status != status_filter
            ):
                continue

            if (
                type_filter != "All"
                and alert.alert_type != type_filter
            ):
                continue

            filtered_alerts.append(alert)

        st.write(
            f"Showing {len(filtered_alerts)} of {total_alerts} alerts"
        )

        st.divider()

        # ALERT CARDS
        if not filtered_alerts:

            st.info("No alerts match your search or filters.")

        else:

            for alert in filtered_alerts:

                with st.container(border=True):

                    header_col, status_col = st.columns([3, 1])

                    with header_col:
                        st.markdown(
                            f"### {alert.alert_code} — {alert.alert_type}"
                        )

                    with status_col:
                        if alert.status == "Open":
                            st.warning("● Open")
                        else:
                            st.success("● Completed")

                    st.write(alert.description)

                    detail_col1, detail_col2, detail_col3 = st.columns(3)

                    with detail_col1:
                        st.write(
                            f"**Doctor:** {alert.doctor.doctor_name}"
                        )

                    with detail_col2:
                        st.write(
                            f"**Account:** {alert.doctor.account.account_name}"
                        )

                    with detail_col3:
                        st.write(
                            f"**Brand:** {alert.brand.brand_name}"
                        )

                    st.caption(f"Alert Date: {alert.alert_date}")

                    if st.button(
                        "View AI Explanation →",
                        key=f"select_alert_{alert.id}",
                        type="primary"
                    ):
                        st.session_state["selected_alert_id"] = alert.id
                        st.session_state["show_ai_dialog"] = True
                        st.rerun()

        # OPEN THE AI EXPLANATION POPUP
        if st.session_state.get("show_ai_dialog", False):
            show_alert_panel()

    finally:
        db.close()

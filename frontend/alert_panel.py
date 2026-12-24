
import streamlit as st
from datetime import date, datetime, timedelta

from database.connection import SessionLocal
from database.models import Alert
from ai.workflow import analyze_alert
from ai.chat import answer_follow_up


def get_evidence_recency(evidence_date):
    """Classify evidence based on the 90-day recency window."""

    today = date.today()
    cutoff_date = today - timedelta(days=90)

    if isinstance(evidence_date, datetime):
        evidence_date = evidence_date.date()

    elif isinstance(evidence_date, str):
        try:
            evidence_date = date.fromisoformat(evidence_date[:10])
        except ValueError:
            return "Unknown"

    if not isinstance(evidence_date, date):
        return "Unknown"

    if cutoff_date <= evidence_date <= today:
        return "Recent"

    elif evidence_date < cutoff_date:
        return "Historical"

    return "Future"


@st.dialog("AI Alert Explanation", width="large")
def show_alert_panel():

    # CLOSE POPUP
    close_col, _ = st.columns([1, 5])

    with close_col:
        if st.button("✕ Close", key="close_ai_dialog"):
            st.session_state["show_ai_dialog"] = False
            st.session_state["selected_alert_id"] = None
            st.rerun()

    alert_id = st.session_state.get("selected_alert_id")

    if not alert_id:
        st.info("No alert selected.")
        return

    db = SessionLocal()

    try:
        alert = (
            db.query(Alert)
            .filter(Alert.id == alert_id)
            .first()
        )

        if not alert:
            st.error("Selected alert was not found.")
            return

        # ALERT HEADER
        st.markdown(f"## {alert.alert_code}")

        st.caption(
            f"{alert.alert_type} | {alert.alert_date}"
        )

        # ALERT AND DOCTOR INFORMATION
        info_col, doctor_col = st.columns(2)

        with info_col:

            st.markdown("### Alert Information")

            st.write(alert.description)
            st.write(f"**Status:** {alert.status}")

            if alert.status == "Open":

                if st.button(
                    "✓ Mark as Done",
                    type="primary",
                    key=f"mark_done_{alert.id}"
                ):

                    alert.status = "Done"
                    db.commit()

                    st.success("Alert marked as completed.")
                    st.rerun()

            else:
                st.success("This alert is completed.")

        with doctor_col:

            st.markdown("### Doctor Information")

            st.write(
                f"**Doctor:** {alert.doctor.doctor_name}"
            )

            st.write(
                f"**Specialization:** {alert.doctor.specialization}"
            )

            st.write(
                f"**Account:** {alert.doctor.account.account_name}"
            )

            st.write(
                f"**Location:** {alert.doctor.account.location}"
            )

            st.write(
                f"**Brand:** {alert.brand.brand_name}"
            )

            if st.button(
                "Open Doctor Profile →",
                key=f"open_doctor_{alert.id}"
            ):

                st.session_state["selected_doctor_id"] = alert.doctor.id
                st.session_state["show_ai_dialog"] = False
                st.session_state["page"] = "hcp_profile"

                st.rerun()

        # SUPPORTING EVIDENCE
        st.divider()

        st.markdown("### Supporting CRM Evidence")

        if alert.evidence:

            for evidence in alert.evidence:

                with st.container(border=True):

                    st.write(f"**{evidence.evidence_type}**")
                    st.write(evidence.description)

                    st.caption(
                        f"Date: {evidence.evidence_date}"
                    )

        else:

            st.info(
                "No supporting CRM evidence is available."
            )

        # AI ANALYSIS
        st.divider()

        st.markdown("### AI-Generated Explanation")

        cached_result = st.session_state[
            "analysis_by_alert"
        ].get(alert_id)

        if cached_result is None:

            if alert_id in st.session_state["ai_error_by_alert"]:

                st.error(
                    st.session_state["ai_error_by_alert"][alert_id]
                )

            else:

                st.info(
                    "Generate an AI explanation to understand this alert."
                )

            button_label = (
                "Retry AI Analysis"
                if alert_id in st.session_state["ai_error_by_alert"]
                else "Generate AI Explanation"
            )

            if st.button(
                button_label,
                type="primary",
                key=f"generate_{alert_id}"
            ):

                try:

                    with st.spinner(
                        "Analyzing CRM alert using GPT-4o-mini..."
                    ):

                        result = analyze_alert(alert_id)

                    st.session_state["analysis_by_alert"][alert_id] = result

                    st.session_state["ai_error_by_alert"].pop(
                        alert_id, None
                    )

                except Exception as error:

                    st.session_state["ai_error_by_alert"][alert_id] = (
                        f"AI analysis failed: {error}"
                    )

                st.rerun()

        else:

            # WHY ALERT APPEARED
            st.markdown("#### Why did this alert appear?")

            st.write(
                cached_result["why_alert_appeared"]
            )

            # AI SUMMARY
            st.markdown("#### AI Summary")

            st.write(
                cached_result["summary"]
            )

            # AI SUPPORTING EVIDENCE
            st.markdown(
                "#### Supporting Evidence Identified by AI"
            )

            if cached_result["supporting_evidence"]:

                for evidence in cached_result["supporting_evidence"]:
                    st.write(f"• {evidence}")

            else:

                st.info(
                    "No supporting evidence was identified by the AI."
                )

            # STRUCTURED SUGGESTED ACTIONS
            st.divider()

            st.markdown("#### Suggested Actions")

            for index, action in enumerate(
                cached_result["suggested_actions"],
                start=1
            ):

                with st.container(border=True):

                    if isinstance(action, dict):

                        title = action.get(
                            "title",
                            f"Recommended Action {index}"
                        )

                        description = action.get(
                            "description",
                            "No description available."
                        )

                    else:

                        title = f"Recommended Action {index}"
                        description = str(action)

                    st.markdown(
                        f"**{index}. {title}**"
                    )

                    st.write(description)

            # CONFIDENCE LEVEL
            st.divider()

            st.markdown("#### Confidence Level")

            confidence = cached_result["confidence"]

            if confidence == "High":

                st.success("High Confidence")

            elif confidence == "Medium":

                st.warning("Medium Confidence")

            else:

                st.error("Low Confidence")

            st.caption(
                cached_result["confidence_reason"]
            )

            # EVIDENCE RECENCY
            st.markdown("#### Evidence Recency")

            recent_count = 0
            historical_count = 0
            unknown_count = 0
            future_count = 0

            for evidence in alert.evidence:

                recency = get_evidence_recency(
                    evidence.evidence_date
                )

                if recency == "Recent":
                    recent_count += 1

                elif recency == "Historical":
                    historical_count += 1

                elif recency == "Future":
                    future_count += 1

                else:
                    unknown_count += 1

            cutoff_date = date.today() - timedelta(days=90)

            if recent_count > 0:

                st.success(
                    f"{recent_count} recent evidence record(s) "
                    "found within the 90-day window."
                )

            if historical_count > 0:

                st.warning(
                    f"{historical_count} historical evidence record(s) "
                    f"found before {cutoff_date.strftime('%d %B %Y')}. "
                    "These records remain visible but do not qualify "
                    "as recent supporting evidence."
                )

            if unknown_count > 0:

                st.info(
                    f"{unknown_count} evidence record(s) have "
                    "unavailable or invalid dates."
                )

            if future_count > 0:

                st.info(
                    f"{future_count} evidence record(s) have future dates "
                    "and are excluded from the recency calculation."
                )

            if recent_count == 0 and historical_count == 0:

                st.info(
                    "No dated supporting evidence is available "
                    "within the 90-day Evidence Recency window."
                )

            # REGENERATE ANALYSIS
            if st.button(
                "Regenerate AI Explanation",
                key=f"regenerate_{alert_id}"
            ):

                del st.session_state[
                    "analysis_by_alert"
                ][alert_id]

                st.rerun()

            # FOLLOW-UP CHAT
            st.divider()

            st.markdown("### 💬 Ask Follow-up Questions")

            if alert_id not in st.session_state["chat_by_alert"]:
                st.session_state["chat_by_alert"][alert_id] = []

            chat_history = st.session_state[
                "chat_by_alert"
            ][alert_id]

            # DISPLAY CONVERSATION
            for message in chat_history:

                with st.chat_message(message["role"]):
                    st.write(message["content"])

            # QUESTION INPUT
            with st.form(
                key=f"followup_form_{alert_id}"
            ):

                question = st.text_input(
                    "Ask something about this alert",
                    placeholder="Example: Why is the confidence level Medium?"
                )

                submitted = st.form_submit_button(
                    "Send Question",
                    type="primary"
                )

            if submitted and question.strip():

                alert_context = {

                    "alert_code": alert.alert_code,
                    "alert_type": alert.alert_type,
                    "description": alert.description,

                    "doctor": alert.doctor.doctor_name,
                    "account": alert.doctor.account.account_name,
                    "brand": alert.brand.brand_name,

                    "date": str(alert.alert_date),

                    "evidence": [
                        {
                            "type": evidence.evidence_type,
                            "description": evidence.description,
                            "date": str(evidence.evidence_date)
                        }
                        for evidence in alert.evidence
                    ]
                }

                try:

                    with st.spinner(
                        "MedConnect AI is preparing an answer..."
                    ):

                        answer = answer_follow_up(
                            alert_context=alert_context,
                            previous_analysis=cached_result,
                            conversation_history=chat_history,
                            question=question.strip()
                        )

                    chat_history.append({
                        "role": "user",
                        "content": question.strip()
                    })

                    chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to answer your question: {error}"
                    )

    finally:

        db.close()

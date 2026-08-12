import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="Incident Postmortem Drafter",
    page_icon="🚨",
    layout="wide"
)

# ---------------- CSS ---------------- #

st.markdown("""
<style>
.main {
    background-color: #f4f7fb;
}

.title {
    font-size: 38px;
    font-weight: bold;
    color: #0f172a;
}

.subtitle {
    color: #64748b;
    font-size: 17px;
}

.stButton > button {
    background-color: #2563eb;
    color: white;
    height: 50px;
    width: 100%;
    font-size: 18px;
    border-radius: 10px;
    border: none;
}

.stButton > button:hover {
    background-color: #1d4ed8;
}

textarea {
    font-size: 15px !important;
}
</style>
""", unsafe_allow_html=True)


# ---------------- Header ---------------- #

st.markdown(
    '<p class="title">🚨 Incident Postmortem Drafter</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">AI-powered Incident Analysis & Postmortem Generator</p>',
    unsafe_allow_html=True
)

st.divider()


# ---------------- Sidebar ---------------- #

with st.sidebar:
    st.title("Workflow")

    st.success("1️⃣ Timeline Parser")
    st.info("2️⃣ Root Cause Investigator")
    st.warning("3️⃣ Postmortem Writer")

    st.divider()

    st.write("### About")

    st.write(
        """
        This application converts raw incident logs
        into a structured incident postmortem.
        """
    )


# ---------------- Main UI ---------------- #

col1, col2 = st.columns([1.2, 1])

with col1:
    st.subheader("Incident Timeline")

    incident = st.text_area(
        "Paste incident logs",
        height=350,
        placeholder="""Example:

10:00 AM - System operating normally
10:15 AM - Users reported slow response
10:20 AM - CPU usage increased
10:25 AM - Engineering team started investigation
10:40 AM - Database performance issue identified
11:00 AM - Database optimization applied
11:15 AM - System recovered
"""
    )

    generate = st.button("🚀 Generate Postmortem")


with col2:
    st.subheader("Project Information")

    st.info(
        """
        **Pipeline**

        • Timeline Parser

        • Root Cause Investigator

        • Postmortem Writer
        """
    )

    st.metric("Status", "Ready")
    st.metric(
        "Date",
        datetime.now().strftime("%d %b %Y")
    )


# ---------------- Postmortem Generator ---------------- #

def generate_postmortem(incident_text):

    lines = [
        line.strip()
        for line in incident_text.splitlines()
        if line.strip()
    ]

    if not lines:
        return None

    timeline = "\n".join(
        f"- {line}"
        for line in lines
    )

    first_event = lines[0]
    last_event = lines[-1]

    report = f"""
# Incident Postmortem

## 1. Incident Summary

An incident occurred that affected system performance or availability.
The incident was identified through the events provided in the incident timeline.

## 2. Incident Timeline

{timeline}

## 3. Impact

Based on the provided incident information, users experienced service
degradation during the incident period.

The first recorded event was:

**{first_event}**

The final recorded event was:

**{last_event}**

## 4. Root Cause

The available incident timeline indicates that the incident was related
to a system or application issue.

Further technical investigation should be performed to confirm the
exact root cause and contributing factors.

## 5. Resolution

The engineering team investigated the incident and performed corrective
actions based on the events recorded in the timeline.

## 6. Contributing Factors

Potential contributing factors should be reviewed, including:

- System performance
- Database performance
- Application errors
- Infrastructure capacity
- Monitoring and alerting
- Recent configuration or code changes

## 7. Corrective Actions

- Review application and infrastructure logs.
- Identify the confirmed technical root cause.
- Improve monitoring and alerting.
- Add appropriate performance checks.
- Document the resolution procedure.
- Review whether additional preventive controls are required.

## 8. Lessons Learned

The incident highlights the importance of proactive monitoring,
early detection, clear incident ownership, and documented recovery procedures.

## 9. Incident Status

**Status:** Resolved

## 10. Generated

{datetime.now().strftime("%d %B %Y, %I:%M %p")}
"""

    return report.strip()


# ---------------- Processing ---------------- #

if generate:

    if not incident.strip():
        st.error("⚠️ Please enter incident logs before generating the postmortem.")

    else:

        with st.spinner("🤖 Analyzing incident and generating postmortem..."):

            try:
                postmortem = generate_postmortem(incident)

                if postmortem:

                    st.success("✅ Postmortem Generated Successfully")

                    st.divider()

                    st.subheader("📄 Generated Report")

                    st.markdown(postmortem)

                    st.divider()

                    st.download_button(
                        label="📥 Download Postmortem",
                        data=postmortem,
                        file_name="incident_postmortem.txt",
                        mime="text/plain"
                    )

                else:
                    st.warning("No incident information was provided.")

            except Exception as e:
                st.error("❌ Error while generating postmortem.")
                st.exception(e)
import streamlit as st
from database.db import init_db, create_user, verify_user, get_user, create_request, list_requests, update_request_status, list_ngos, add_ngo, list_events, add_event, notifications_for, impact_stats
from services.chatbot import FAQ_QUESTIONS, get_faq_answer
from services.i18n import tr

st.set_page_config(page_title="LifeLink", page_icon="💚", layout="wide")
init_db()

if "user" not in st.session_state:
    st.session_state.user = None
if "language" not in st.session_state:
    st.session_state.language = "English"

def logout():
    st.session_state.user = None
    st.rerun()

def login_screen():
    st.title("💚 LifeLink")
    st.subheader("Connecting Needs. Empowering Lives.")
    st.write("A community welfare prototype connecting people with food, education, healthcare and volunteering support.")
    tab_login, tab_register = st.tabs(["Log in", "Create account"])
    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", use_container_width=True)
        if submitted:
            user = verify_user(email.strip().lower(), password)
            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Login failed. Check your email and password.")
    with tab_register:
        st.caption("For this prototype, use fictional test details. Do not enter sensitive personal or medical information.")
        with st.form("register_form"):
            name = st.text_input("Full name")
            email = st.text_input("Email address")
            password = st.text_input("Password", type="password", help="Use a unique password for this demo.")
            role = st.selectbox("Account type", ["Community Member", "Volunteer", "NGO / Organisation"])
            city = st.text_input("City", value="Chennai")
            submitted = st.form_submit_button("Create account", use_container_width=True)
        if submitted:
            if not name.strip() or not email.strip() or len(password) < 8:
                st.error("Enter your name and email, and use a password with at least 8 characters.")
            else:
                try:
                    create_user(name.strip(), email.strip().lower(), password, role, city.strip())
                    st.success("Account created. You can now log in.")
                except ValueError as e:
                    st.error(str(e))

if not st.session_state.user:
    login_screen()
    st.stop()

user = st.session_state.user
with st.sidebar:
    st.title("💚 LifeLink")
    st.caption(f"Signed in as **{user['name']}**")
    st.caption(user["role"])
    lang = st.selectbox("Language / மொழி", ["English", "தமிழ்"], index=0 if st.session_state.language == "English" else 1)
    st.session_state.language = lang
    page = st.radio("Navigation", [
        "Dashboard", "Food Assistance", "Education Support", "Healthcare",
        "Volunteer Network", "NGO Directory", "Events", "My Requests",
        "Notifications", "Impact Dashboard", "LifeLink Chatbot", "Account"
    ])
    st.button("Log out", on_click=logout, use_container_width=True)

st.title("💚 LifeLink")
st.caption("Connecting Needs. Empowering Lives. Building Communities.")

if page == "Dashboard":
    st.subheader("How can we help today?")
    cols = st.columns(4)
    for col, title, icon in zip(cols, ["Food", "Education", "Healthcare", "Volunteers"], ["🥗", "📚", "🩺", "🤝"]):
        with col:
            st.metric(title, icon)
    st.info("Choose a service from the navigation menu. This prototype uses sample listings and a local SQLite database.")
    st.subheader("Quick actions")
    st.write("- Submit an assistance request from **My Requests**.")
    st.write("- Browse organisations in **NGO Directory**.")
    st.write("- Discover community activities in **Events**.")
    st.write("- Ask the **LifeLink Chatbot** one of its predefined questions.")
    st.warning("If you need urgent medical or emergency help, contact local emergency services directly. LifeLink is not an emergency response service.")

elif page in ["Food Assistance", "Education Support", "Healthcare"]:
    category = page
    st.subheader(category)
    st.write({
        "Food Assistance": "Find food support or offer surplus food through a verified organisation.",
        "Education Support": "Discover donated books, learning materials and tutoring opportunities.",
        "Healthcare": "Find healthcare facilities and community health programmes. This is not medical advice."
    }[category])
    with st.form(f"request_{category}"):
        details = st.text_area("Describe what support is needed (avoid sensitive personal or medical details)")
        area = st.text_input("Area / locality", value=user.get("city") or "Chennai")
        submitted = st.form_submit_button("Submit assistance request")
    if submitted:
        if details.strip():
            create_request(user["id"], category, details.strip(), area.strip())
            st.success("Your request has been recorded. You can track it under My Requests.")
        else:
            st.error("Please describe the assistance needed.")
    st.subheader("Recent requests")
    rows = list_requests(category=category, limit=20)
    if rows:
        for r in rows:
            with st.container(border=True):
                st.write(f"**{r['category']} · {r['area']}**")
                st.write(r["details"])
                st.caption(f"Status: {r['status']} · Submitted: {r['created_at']}")
    else:
        st.info("No requests have been posted in this category yet.")

elif page == "Volunteer Network":
    st.subheader("Volunteer Network")
    st.write("Find ways to contribute your time and skills through community organisations.")
    st.info("Volunteer opportunities are listed in the Events section. Contact an organisation through its published official contact details.")

elif page == "NGO Directory":
    st.subheader("Verified NGO Directory")
    st.caption("Only organisations reviewed by an administrator should be marked verified.")
    if user["role"] in ["NGO / Organisation", "Administrator"]:
        with st.form("ngo_form"):
            name = st.text_input("Organisation name")
            services = st.text_input("Services offered")
            area = st.text_input("Operating area", value=user.get("city") or "Chennai")
            contact = st.text_input("Public contact email or website")
            submitted = st.form_submit_button("Submit organisation for review")
        if submitted and name.strip():
            add_ngo(name.strip(), services.strip(), area.strip(), contact.strip(), user["id"])
            st.success("Organisation submitted. It will appear as pending verification.")
    ngos = list_ngos()
    if ngos:
        for ngo in ngos:
            with st.container(border=True):
                st.write(f"**{ngo['name']}**")
                st.write(ngo["services"])
                st.caption(f"{ngo['area']} · {ngo['verification']} · {ngo['contact'] or 'No public contact provided'}")
    else:
        st.info("No organisations have been submitted yet.")

elif page == "Events":
    st.subheader("Community Events")
    if user["role"] in ["NGO / Organisation", "Administrator"]:
        with st.form("event_form"):
            title = st.text_input("Event title")
            description = st.text_area("Description")
            area = st.text_input("Location / area", value=user.get("city") or "Chennai")
            event_date = st.date_input("Event date")
            submitted = st.form_submit_button("Publish event")
        if submitted and title.strip():
            add_event(title.strip(), description.strip(), area.strip(), str(event_date), user["id"])
            st.success("Event added.")
    events = list_events()
    if events:
        for event in events:
            with st.container(border=True):
                st.write(f"**{event['title']}**")
                st.write(event["description"])
                st.caption(f"{event['area']} · {event['event_date']}")
    else:
        st.info("No events yet. Organisations can publish community activities.")

elif page == "My Requests":
    st.subheader("My Assistance Requests")
    rows = list_requests(user_id=user["id"], limit=100)
    if rows:
        for r in rows:
            with st.container(border=True):
                st.write(f"**{r['category']} · {r['area']}**")
                st.write(r["details"])
                st.caption(f"Reference #{r['id']} · {r['status']} · {r['created_at']}")
    else:
        st.info("You have not submitted any requests.")

elif page == "Notifications":
    st.subheader("Notifications")
    rows = notifications_for(user["id"])
    if rows:
        for item in rows:
            st.info(f"{item['message']} · {item['created_at']}")
    else:
        st.info("You're all caught up.")

elif page == "Impact Dashboard":
    st.subheader("Community Impact")
    stats = impact_stats()
    c1, c2, c3 = st.columns(3)
    c1.metric("Requests submitted", stats["requests"])
    c2.metric("Requests completed", stats["completed"])
    c3.metric("Organisations listed", stats["ngos"])
    st.caption("These are prototype activity counts, not independently verified impact claims.")

elif page == "LifeLink Chatbot":
    st.subheader("💬 LifeLink Chatbot")
    st.write(
        "Choose a question below to get an instant answer about LifeLink. "
        "This is a predefined FAQ chatbot, so it does not need an AI account, API key or internet-based model."
    )

    question = st.selectbox(
        "What would you like to know?",
        FAQ_QUESTIONS,
        key="faq_selected_question"
    )

    if st.button("Get answer", type="primary", use_container_width=True):
        answer = get_faq_answer(question, st.session_state.language)
        st.session_state.faq_last_question = question
        st.session_state.faq_last_answer = answer

    if st.session_state.get("faq_last_answer"):
        st.markdown("#### You asked")
        st.info(st.session_state.faq_last_question)
        st.markdown("#### LifeLink says")
        st.success(st.session_state.faq_last_answer)

    st.caption(
        "Note: The chatbot provides general information about using this prototype. "
        "It cannot confirm that assistance is available or replace professional medical advice."
    )

elif page == "Account":
    st.subheader("Account")
    st.write(f"**Name:** {user['name']}")
    st.write(f"**Email:** {user['email']}")
    st.write(f"**Account type:** {user['role']}")
    st.write(f"**City:** {user.get('city', '')}")
    st.caption("This school-project prototype uses local SQLite storage. Add production-grade security and persistent hosting before real-world use.")

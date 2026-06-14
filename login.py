import streamlit as st

USERS = {
    "admin":"admin123",
    "officer":"officer123"
}

def login():

    st.sidebar.title("Login")

    username = st.sidebar.text_input("Username")

    password = st.sidebar.text_input(
        "Password",
        type="password"
    )

    if st.sidebar.button("Login"):

        if username in USERS:

            if USERS[username] == password:

                st.session_state.logged_in = True
                st.session_state.user = username

            else:
                st.error("Wrong Password")

        else:
            st.error("User Not Found")
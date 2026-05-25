import streamlit as st
import streamlit_app

# Render still calls 'app.py' by default. We redirect it to 'streamlit_app.py' here.
if __name__ == "__main__":
    streamlit_app.main()

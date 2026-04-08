import streamlit as st
import main

# Render still calls 'app.py' by default. We redirect it to 'main.py' here.
if __name__ == "__main__":
    main.main()

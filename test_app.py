import streamlit as st

st.title("🏥 Healthcare Chatbot Test")
st.write("If you can see this, Streamlit is working!")

with st.sidebar:
    st.title("🔧 System Controls")
    if st.button("🚀 Test Button"):
        st.success("Button works!")

st.write("This is a simple test to verify the app structure works.")

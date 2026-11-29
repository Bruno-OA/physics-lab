import streamlit as st
from web_launcher import mostrar
st.set_page_config(page_title='ADO 1 | Lançamento de projéteis', layout='wide')
st.page_link('streamlit_app.py', label='Voltar ao início', icon='🏠')
st.title('ADO 1 · Lançamento de projéteis')
mostrar('projetil')

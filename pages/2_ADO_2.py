import streamlit as st
from web_launcher import mostrar
st.set_page_config(page_title='ADO 2 | Sistemas de forças', layout='wide')
st.page_link('streamlit_app.py', label='Voltar ao início', icon='🏠')
st.title('ADO 2 · Sistemas de forças')
opcoes = {'Plano inclinado, atrito e tração':'atrito', 'Força centrípeta':'centripeta', 'Força de arrasto':'arrasto'}
selecao = st.radio('Escolha o simulador', list(opcoes), horizontal=True)
mostrar(opcoes[selecao])

import streamlit as st

st.set_page_config(page_title='Laboratório Virtual de Física', page_icon='⚛️', layout='wide')
st.title('Laboratório Virtual de Física')
st.markdown('**Atividades de desenvolvimento orientado — ADO 1, 2 e 3**')
st.write('Selecione uma atividade para abrir o simulador original diretamente no navegador.')
st.divider()
for path, name, desc in [
    ('pages/1_ADO_1.py', 'ADO 1 · Lançamento de projéteis', 'Trajetória, gravidade, ângulo e velocidade inicial.'),
    ('pages/2_ADO_2.py', 'ADO 2 · Sistemas de forças', 'Plano inclinado, força centrípeta e força de arrasto.'),
    ('pages/3_ADO_3.py', 'ADO 3 · Colisões elásticas', 'Momento linear, energia cinética, impulso e força média.'),
]:
    with st.container(border=True):
        st.subheader(name)
        st.write(desc)
        st.page_link(path, label='Abrir atividade', icon='➡️')
st.divider()
st.caption('Simulações em Python, NumPy e Matplotlib. Os cálculos são executados no navegador.')

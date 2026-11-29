# Validação do protótipo

## Executado neste ambiente

- Python 3.13, NumPy 2.3.5 e Matplotlib 3.10.8: 6 testes automatizados concluídos com sucesso (`python -m unittest discover -s tests -v`).
- ADO 1: inicialização, slider de velocidade, seleção de planeta, sobreposição, lançamento animado, limpeza de curvas, alcance analítico.
- ADO 2 / plano inclinado: inicialização, alteração de massa, animação, pausa, reinício.
- ADO 2 / centrípeta: inicialização, velocidade, animação, pausa, reinício.
- ADO 2 / arrasto: inicialização, coeficiente, animação, pausa, reinício, seleção do modo quadrático.
- ADO 3: inicialização, avanço temporal, pausa, caso 3, conservação de momento e energia, alteração de massa, reinício, retomada.
- HTML dos cinco simuladores: fonte original incorporada sem mudança de bytes.
- Compilação sintática dos arquivos Python e verificação de integridade contra o ZIP original.

## Limitações

Não foi possível instalar Streamlit nem baixar Pyodide neste ambiente isolado (sem resolução DNS/acesso ao CDN). A tentativa de automação no Chromium também foi bloqueada/restrita pelo ambiente. Portanto, **não houve teste de ponta a ponta com Streamlit Community Cloud e Pyodide reais**. Os testes acima validam a camada Python com Matplotlib nativo, não garantem desempenho nem compatibilidade completa do runtime WebAssembly. O protótipo ainda não está publicado.

## Checklist final antes de enviar ao professor

- [ ] Abrir o link público em uma janela anônima, sem login.
- [ ] ADO 1: alterar velocidade, ângulo, altura e gravidade; trocar de planeta; marcar sobreposição; lançar, limpar e lançar novamente.
- [ ] ADO 2 / plano inclinado: mudar parâmetros, animar, pausar e reiniciar.
- [ ] ADO 2 / força centrípeta: mudar massa, raio e velocidade; iniciar, pausar e reiniciar.
- [ ] ADO 2 / arrasto: testar linear e quadrático, parâmetros, animação e reinício.
- [ ] ADO 3: testar os três casos, sliders, pausa, retomada, reinício e situação sem colisão.
- [ ] Trocar de página e voltar ao menu; verificar que o simulador carrega e responde novamente.
- [ ] Testar com Chrome ou Edge atualizado, de preferência no computador que será usado na apresentação.
- [ ] Confirmar que o endereço pode ser acessado sem permissões da sua conta GitHub.

Se algum item falhar, não é necessário alterar o código físico: registre o simulador, a ação e a mensagem do erro para corrigir a camada web.

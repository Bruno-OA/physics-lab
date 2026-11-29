# Laboratório Virtual de Física

Portal único para os três ADOs, com cinco simuladores Python originais. A entrega é somente o site funcional: sem relatórios, executáveis ou materiais extras.

## Publicar no Streamlit Community Cloud

1. Extraia o ZIP. Abra a pasta `physics-lab`.
2. Crie um repositório **público** em https://github.com/new (nome sugerido: `physics-lab`). Não é necessário criar um README pelo GitHub.
3. Envie o **conteúdo** da pasta ao GitHub, mantendo a estrutura. O arquivo `streamlit_app.py` deve ficar na raiz do repositório. Confira que a pasta oculta `.streamlit` também foi enviada.
4. Abra https://share.streamlit.io/ e crie uma conta; conecte sua conta do GitHub e autorize o Streamlit Community Cloud.
5. Selecione **Create app** e a opção de publicar uma aplicação existente do GitHub.
6. Configure: Repository = `SEU_USUARIO/physics-lab`; Branch = `main`; Main file path = `streamlit_app.py`. Em Advanced settings, selecione Python 3.12 se disponível. O nome da URL é opcional e depende de disponibilidade.
7. Clique em Deploy. A aplicação instala a dependência Streamlit automaticamente a partir de `requirements.txt`.
8. Abra o endereço gerado em uma janela anônima, sem login, e confira as três atividades seguindo o checklist abaixo. Envie esse endereço ao professor apenas depois de validar tudo.

Documentação oficial:
- Conta: https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/create-your-account
- GitHub: https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/connect-your-github-account
- Deploy: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

### Enviar pelo terminal (alternativa ao upload pelo site)

Após criar um repositório vazio, abra o PowerShell dentro da pasta extraída `physics-lab`:

```powershell
git init
git add .
git commit -m "Publica os três ADOs de física"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/physics-lab.git
git push -u origin main
```

Substitua `SEU_USUARIO` pelo seu usuário. O Git pode solicitar autenticação.

## Rodar localmente (opcional)

Python 3.12 recomendado. No PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Abra o endereço local que o Streamlit indicar. É necessário acesso à internet para baixar Pyodide, NumPy e Matplotlib dentro do navegador. Não é necessário instalar Python no computador do professor.

## Arquitetura

- `streamlit_app.py`: menu principal.
- `pages/`: uma página por ADO; ADO 2 tem um seletor para os três simuladores.
- `simuladores/`: cinco arquivos de simulação originais, mais o menu Tkinter original do ADO 2 (preservado, não executado na web).
- `web_launcher.py`: lê e incorpora os arquivos Python originais no HTML; não contém cálculos físicos.
- `web/player.html`: carregamento do runtime Pyodide 0.27.7, canvas, eventos do mouse e botões auxiliares.
- `web/browser_backend.py`: backend gráfico Matplotlib/Agg com eventos e temporizadores no navegador.
- `web/bootstrap.py`: executa os módulos sem modificar seus arquivos, mantém referências dos widgets e das animações.
- `tests/`: testes locais; `VALIDACAO.md`: resultados, limitações e checklist.
- `.streamlit/config.toml`: tema e configuração de hospedagem.

### Por que Pyodide junto com Streamlit?

Streamlit não expõe automaticamente outras portas do servidor. O backend WebAgg convencional precisaria de uma conexão WebSocket pública adicional. Nesta versão, o Streamlit hospeda apenas o portal e a interface HTML; o Python dos simuladores roda dentro do navegador via WebAssembly. Cada aba tem sua própria instância. NumPy e Matplotlib vêm do CDN do Pyodide. Não há API adicional, servidor extra, banco de dados, token ou conta para o professor.

O código de cada simulador foi mantido byte por byte. A camada web troca o backend gráfico e usa o redesenho integral de quadros em vez de blitting; não muda fórmulas, parâmetros ou callbacks originais. O menu Tkinter é substituído na navegação web, sem alterar seu arquivo. O desempenho visual pode variar conforme o computador e navegador. O primeiro carregamento baixa o interpretador e bibliotecas; não feche a página antes de concluir. Em computadores com políticas restritivas, confirme se `cdn.jsdelivr.net` e WebAssembly são permitidos.

## Troubleshooting

- Se o Streamlit não encontrar o aplicativo, confira se `streamlit_app.py` está na raiz e se a branch é `main`.
- Se aparecer um erro no próprio simulador, copie a mensagem exibida e confira a internet, bloqueios de CDN e suporte a WebAssembly. Use Chrome ou Edge atualizado.
- Se estiver pequeno, amplie a janela e recolha a barra lateral do Streamlit. O canvas é responsivo e preserva o layout original.
- Se uma aplicação gratuita ficar adormecida, reabra e aguarde a inicialização antes de entregar o link.
- Após mudar arquivos, envie um novo commit ao GitHub. O Streamlit normalmente atualiza a aplicação automaticamente.

## Testes locais

```powershell
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests -v
```

A suíte nativa valida a inicialização, os eventos e a lógica original usando Matplotlib real. Ela não substitui o teste no navegador com o runtime WebAssembly real. Consulte `VALIDACAO.md`.

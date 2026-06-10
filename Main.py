import streamlit as st
import datetime
import calendar
import hashlib
import json
import os

# Configuracao estrita da pagina (PGC - Visual Dark Premium)
st.set_page_config(
    page_title="Project Game Calendar",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilizacao CSS corporativa e grade tradicional do calendario
st.markdown("""
    <style>
    .reportview-container .main .block-container{ max-width: 1200px; }
    button { border-radius: 4px !important; }
    div.stButton > button:first-child {
        background-color: #1f538d;
        color: white;
    }
    .calendar-table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 10px;
        background-color: #1e1e1e;
    }
    .calendar-table th {
        border: 1px solid #444444;
        padding: 12px;
        text-align: center;
        background-color: #2d2d2d;
        color: #ffffff;
        font-weight: bold;
    }
    .calendar-table td {
        border: 1px solid #444444;
        padding: 15px;
        text-align: left;
        vertical-align: top;
        width: 14.28%;
        height: 90px;
        color: #e0e0e0;
    }
    .calendar-day-number { font-weight: bold; display: block; margin-bottom: 5px; }
    .calendar-alert { color: #ff4b4b; font-size: 0.8rem; font-weight: bold; }
    .calendar-event-item {
        background-color: #262730;
        padding: 2px 6px;
        border-left: 3px solid #1f538d;
        margin-top: 4px;
        font-size: 0.75rem;
        border-radius: 2px;
    }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# FUNÇÕES DO BANCO DE DADOS LOCAL (JSON)
# ==========================================
ARQUIVO_BANCO = "banco_usuarios.json"

def carregar_banco():
    if os.path.exists(ARQUIVO_BANCO):
        with open(ARQUIVO_BANCO, "r") as f:
            return json.load(f)
    return {"usuarios": {}}

def salvar_banco(dados):
    with open(ARQUIVO_BANCO, "w") as f:
        json.dump(dados, f, indent=4)

def criptografar_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()

# Inicializacao do Banco de Dados Geral
banco_dados = carregar_banco()

# ==========================================
# CONTROLE DE SESSÃO E INICIALIZAÇÃO DE ESTADO
# ==========================================
if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = None

if "dados_usuario" not in st.session_state:
    st.session_state.dados_usuario = {"jogos": [], "rotinas": [], "farms": [], "eventos_calendario": []}

if "id_contador" not in st.session_state:
    st.session_state.id_contador = 100

if "ano_atual" not in st.session_state:
    st.session_state.ano_atual = datetime.date.today().year
if "mes_atual" not in st.session_state:
    st.session_state.mes_atual = datetime.date.today().month

# ==========================================
# BARRA LATERAL: AUTENTICAÇÃO E NAVEGAÇÃO
# ==========================================
with st.sidebar:
    st.title("PGC")
    st.caption("Project Game Calendar")
    st.write("---")
    
    if st.session_state.usuario_logado is None:
        st.subheader("Acesso ao Sistema")
        aba_auth = st.tabs(["Login", "Criar Conta"])
        
        with aba_auth[0]:
            with st.form("form_login"):
                user_input = st.text_input("Usuario:").strip().lower()
                senha_input = st.text_input("Senha:", type="password")
                if st.form_submit_button("Entrar", use_container_width=True):
                    if user_input in banco_dados["usuarios"]:
                        if banco_dados["usuarios"][user_input]["senha"] == criptografar_senha(senha_input):
                            st.session_state.usuario_logado = user_input
                            st.session_state.dados_usuario = banco_dados["usuarios"][user_input]["dados"]
                            st.rerun()
                        else:
                            st.error("Senha incorreta.")
                    else:
                        st.error("Usuario nao encontrado.")
                        
        with aba_auth[1]:
            with st.form("form_cadastro"):
                novo_user = st.text_input("Escolha um Usuario:").strip().lower()
                nova_senha = st.text_input("Escolha uma Senha:", type="password")
                if st.form_submit_button("Cadastrar Conta", use_container_width=True):
                    if novo_user and nova_senha:
                        if novo_user in banco_dados["usuarios"]:
                            st.sidebar.error("Este usuario ja existe.")
                        else:
                            banco_dados["usuarios"][novo_user] = {
                                "senha": criptografar_senha(nova_senha),
                                "dados": {"jogos": [], "rotinas": [], "farms": [], "eventos_calendario": []}
                            }
                            salvar_banco(banco_dados)
                            st.sidebar.success("Conta criada! Faca login.")
                    else:
                        st.sidebar.error("Preencha todos os campos.")
                        
        st.write("---")
        st.info("Faca login para acessar ou criar seus dados de forma organizada.")
        modulo = None
    else:
        st.write(f"Conectado como: **{st.session_state.usuario_logado.upper()}**")
        if st.button("Sair da Conta", use_container_width=True):
            st.session_state.usuario_logado = None
            st.session_state.dados_usuario = {"jogos": [], "rotinas": [], "farms": [], "eventos_calendario": []}
            st.rerun()
            
        st.write("---")
        modulo = st.radio(
            "Modulos do Sistema:",
            ["Gerenciar Meus Jogos", "Agenda e Cronogramas", "Rotinas Diarias e Semanais", "Objetivos de Farm"]
        )

# ==========================================
# FUNÇÃO DE SINCRONIZAÇÃO DE DADOS
# ==========================================
def atualizar_dados_no_banco():
    if st.session_state.usuario_logado:
        banco_dados["usuarios"][st.session_state.usuario_logado]["dados"] = st.session_state.dados_usuario
        salvar_banco(banco_dados)

# ==========================================
# FLUXO PRINCIPAL DO APLICATIVO
# ==========================================
if st.session_state.usuario_logado is None:
    st.header("Project Game Calendar")
    st.write("Bem-vindo ao PGC. Centralize e gerencie seus cronogramas, diárias e inventários de jogos de forma totalmente individual.")
    st.info("Por favor, utilize a barra lateral para fazer login ou criar uma nova conta de acesso.")

elif modulo == "Gerenciar Meus Jogos":
    st.header("Gerenciamento de Titulos")
    st.write("Cadastre ou remova os titulos que voce acompanha para alimentar os filtros do seu painel pessoal.")
    
    col_add, col_list = st.columns(2)
    with col_add:
        st.subheader("Cadastrar Novo Jogo")
        with st.form("form_add_jogo", clear_on_submit=True):
            novo_jogo = st.text_input("Nome do Jogo / Gacha:", placeholder="Ex: Nome do Jogo")
            if st.form_submit_button("Confirmar Cadastro") and novo_jogo:
                if novo_jogo not in st.session_state.dados_usuario["jogos"]:
                    st.session_state.dados_usuario["jogos"].append(novo_jogo)
                    atualizar_dados_no_banco()
                    st.rerun()
                    
    with col_list:
        st.subheader("Jogos Ativos")
        if not st.session_state.dados_usuario["jogos"]:
            st.info("Nenhum jogo cadastrado na sua conta.")
        else:
            for jogo in st.session_state.dados_usuario["jogos"]:
                c_nome, c_del = st.columns([3, 1])
                with c_nome:
                    st.text(f"  {jogo}")
                with c_del:
                    if st.button("Remover", key=f"del_j_{jogo}"):
                        st.session_state.dados_usuario["jogos"].remove(jogo)
                        st.session_state.dados_usuario["rotinas"] = [r for r in st.session_state.dados_usuario["rotinas"] if r["jogo"] != jogo]
                        st.session_state.dados_usuario["farms"] = [f for f in st.session_state.dados_usuario["farms"] if f["jogo"] != jogo]
                        st.session_state.dados_usuario["eventos_calendario"] = [e for e in st.session_state.dados_usuario["eventos_calendario"] if e["jogo"] != jogo]
                        atualizar_dados_no_banco()
                        st.rerun()

elif modulo == "Agenda e Cronogramas":
    st.header("Calendario de Eventos")
    st.write("Monitore e fixe datas importantes, manutencoes e prazos de banners para qualquer ano.")
    
    c_ano, c_mes = st.columns(2)
    with c_ano:
        st.session_state.ano_atual = st.number_input("Ano", min_value=2020, max_value=2100, value=st.session_state.ano_atual)
    with c_mes:
        nomes_meses = ["Janeiro", "Fevereiro", "Marco", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
        st.session_state.mes_atual = st.selectbox("Mes", range(1, 13), index=st.session_state.mes_atual - 1, format_func=lambda x: nomes_meses[x-1])
        
    st.write("---")
    col_cal, col_form_ev = st.columns([2, 1])
    
    with col_cal:
        cal_matriz = calendar.monthcalendar(st.session_state.ano_atual, st.session_state.mes_atual)
        html_calendario = '<table class="calendar-table">'
        html_calendario += '<tr><th>Seg</th><th>Ter</th><th>Qua</th><th>Qui</th><th>Sex</th><th>Sab</th><th>Dom</th></tr>'
        
        for semana in cal_matriz:
            html_calendario += '<tr>'
            for dia in semana:
                if dia == 0:
                    html_calendario += '<td></td>'
                else:
                    data_str = f"{st.session_state.ano_atual}-{str(st.session_state.mes_atual).zfill(2)}-{str(dia).zfill(2)}"
                    evs_do_dia = [e for e in st.session_state.dados_usuario["eventos_calendario"] if e["data"] == data_str]
                    
                    html_calendario += '<td>'
                    if evs_do_dia:
                        html_calendario += f'<span class="calendar-day-number">{dia} <span class="calendar-alert">(Alerta)</span></span>'
                        for ev in evs_do_dia:
                            html_calendario += f'<div class="calendar-event-item"><b>{ev["jogo"]}</b>: {ev["titulo"]}</div>'
                    else:
                        html_calendario += f'<span class="calendar-day-number">{dia}</span>'
                    html_calendario += '</td>'
            html_calendario += '</tr>'
        html_calendario += '</table>'
        st.markdown(html_calendario, unsafe_allow_html=True)
                            
    with col_form_ev:
        st.subheader("Adicionar Evento")
        if not st.session_state.dados_usuario["jogos"]:
            st.warning("Cadastre um jogo primeiro para poder fixar eventos.")
        else:
            with st.form("form_novo_evento", clear_on_submit=True):
                j_ev = st.selectbox("Jogo correspondente", st.session_state.dados_usuario["jogos"])
                t_ev = st.text_input("Titulo do Evento:")
                d_ev = st.date_input("Data do Evento", datetime.date(st.session_state.ano_atual, st.session_state.mes_atual, 1))
                
                if st.form_submit_button("Fixar na Agenda") and t_ev:
                    st.session_state.dados_usuario["eventos_calendario"].append({
                        "data": str(d_ev),
                        "jogo": j_ev,
                        "titulo": t_ev
                    })
                    atualizar_dados_no_banco()
                    st.rerun()
                
        st.write("---")
        st.subheader("Eventos deste Mes")
        prefixo_mes = f"{st.session_state.ano_atual}-{str(st.session_state.mes_atual).zfill(2)}"
        eventos_filtrados = [e for e in st.session_state.dados_usuario["eventos_calendario"] if e["data"].startswith(prefixo_mes)]
        
        if not eventos_filtrados:
            st.info("Nenhum evento agendado para este mes.")
        else:
            for e in eventos_filtrados:
                c_ev_txt, c_ev_del = st.columns([3, 1])
                with c_ev_txt:
                    st.write(f"Dia {e['data'][-2:]} | {e['jogo']}: {e['titulo']}")
                with c_del:
                    if st.button("X", key=f"del_ev_{e['data']}_{e['titulo']}"):
                        st.session_state.dados_usuario["eventos_calendario"].remove(e)
                        atualizar_dados_no_banco()
                        st.rerun()

elif modulo == "Rotinas Diarias e Semanais":
    st.header("Minhas Rotinas e Resets")
    st.write("Controle de atividades recorrentes. Marque o check para limpar a sua lista pessoal.")
    
    st.subheader("Nova Rotina de Jogo")
    if not st.session_state.dados_usuario["jogos"]:
        st.warning("Cadastre um jogo primeiro para poder criar rotinas.")
    else:
        with st.form("form_nova_rotina", clear_on_submit=True):
            c1, c2, c3 = st.columns([2, 2, 1])
            with c1:
                j_rot = st.selectbox("Jogo", st.session_state.dados_usuario["jogos"])
            with c2:
                n_rot = st.text_input("Atividade:", placeholder="Ex: Completar missao diaria")
            with c3:
                t_rot = st.selectbox("Frequencia", ["Diaria", "Semanal"])
                
            if st.form_submit_button("Inserir Rotina") and n_rot:
                st.session_state.id_contador = int(st.session_state.id_contador) + 1
                st.session_state.dados_usuario["rotinas"].append({
                    "id": st.session_state.id_contador,
                    "jogo": j_rot,
                    "nome": n_rot,
                    "tipo": t_rot,
                    "status": "Pendente"
                })
                atualizar_dados_no_banco()
                st.rerun()
            
    st.write("---")
    col_pendentes, col_concluidas = st.columns(2)
    
    with col_pendentes:
        st.subheader("Atividades Pendentes")
        pendentes = [r for r in st.session_state.dados_usuario["rotinas"] if r["status"] == "Pendente"]
        if not pendentes:
            st.success("Todas as atividades concluidas.")
        else:
            for r in pendentes:
                c_chk, c_txt = st.columns([1, 4])
                with c_chk:
                    if st.button("Check", key=f"chk_rot_{r['id']}"):
                        r["status"] = "Concluido"
                        atualizar_dados_no_banco()
                        st.rerun()
                with c_txt:
                    st.write(f"**[{r['jogo']}]** {r['nome']} ({r['tipo']})")
                    
    with col_concluidas:
        st.subheader("Concluidas")
        concluidas = [r for r in st.session_state.dados_usuario["concluidas"] if r["status"] == "Concluido"] if "concluidas" in st.session_state.dados_usuario else [r for r in st.session_state.dados_usuario["rotinas"] if r["status"] == "Concluido"]
        if not concluidas:
            st.caption("Nenhuma atividade concluida nesta sessao.")
        else:
            for r in concluidas:
                c_txt, c_del = st.columns([4, 1])
                with c_txt:
                    st.markdown(f"~~**[{r['jogo']}]** {r['nome']}~~")
                with c_del:
                    if st.button("Excluir", key=f"del_rot_{r['id']}"):
                        if r in st.session_state.dados_usuario["rotinas"]:
                            st.session_state.dados_usuario["rotinas"].remove(r)
                        elif "concluidas" in st.session_state.dados_usuario and r in st.session_state.dados_usuario["concluidas"]:
                            st.session_state.dados_usuario["concluidas"].remove(r)
                        atualizar_dados_no_banco()
                        st.rerun()

elif modulo == "Objetivos de Farm":
    st.header("Controle de Objetivos de Farm")
    st.write("Gerencie suas metas de itens de forma isolada. O progresso é salvo instantaneamente na sua conta.")
    
    st.subheader("Adicionar Novo Alvo de Farm")
    if not st.session_state.dados_usuario["jogos"]:
        st.warning("Cadastre um jogo primeiro para poder criar metas de farm.")
    else:
        with st.form("form_novo_farm", clear_on_submit=True):
            c1, c2, c3 = st.columns([2, 2, 1])
            with c1:
                j_farm = st.selectbox("Jogo Relacionado", st.session_state.dados_usuario["jogos"])
            with c2:
                n_farm = st.text_input("Nome do Item / Objetivo", placeholder="Ex: Nome do Item")
            with c3:
                m_farm = st.number_input("Quantidade Necessaria", min_value=1, value=1, step=1)
                
            if st.form_submit_button("Adicionar Alvo") and n_farm:
                st.session_state.id_contador = int(st.session_state.id_contador) + 1
                st.session_state.dados_usuario["farms"].append({
                    "id": st.session_state.id_contador,
                    "jogo": j_farm,
                    "nome": n_farm,
                    "meta": int(m_farm),
                    "atual": 0
                })
                atualizar_dados_no_banco()
                st.rerun()
            
    st.write("---")
    st.subheader("Farms Ativos")
    
    if not st.session_state.dados_usuario["farms"]:
        st.info("Nenhum objetivo de farm pendente.")
    else:
        for idx, farm in enumerate(st.session_state.dados_usuario["farms"]):
            falta = max(0, farm["meta"] - farm["atual"])
            
            with st.container():
                col_dados, col_input, col_action = st.columns([3, 1, 1])
                
                with col_dados:
                    st.markdown(f"#### {farm['nome']} — {farm['jogo']}")
                    st.write(f"Meta: **{farm['meta']}** | Restante: **{falta}**")
                    porcentagem = min(1.0, farm["atual"] / farm["meta"])
                    st.progress(porcentagem)
                    
                with col_input:
                    novo_val = st.number_input(
                        "Quantidade",
                        min_value=0,
                        value=int(farm["atual"]),
                        step=1,
                        key=f"user_farm_{farm['id']}"
                    )
                    if novo_val != farm["atual"]:
                        st.session_state.dados_usuario["farms"][idx]["atual"] = novo_val
                        atualizar_dados_no_banco()
                        st.rerun()
                        
                with col_action:
                    st.write("")
                    if st.button("Concluir / Apagar", key=f"del_farm_{farm['id']}", use_container_width=True):
                        st.session_state.dados_usuario["farms"].pop(idx)
                        atualizar_dados_no_banco()
                        st.rerun()
            st.write("---")
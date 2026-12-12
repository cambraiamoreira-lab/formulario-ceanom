import base64
import re
from pathlib import Path
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

import streamlit as st

st.set_page_config(
    page_title="CEANoM - Formulário de Atendimento",
    page_icon="🐾",
    layout="centered",
)

# ------------------------------------------------------------------
# CONTATOS DO CENTRO (opcional)
# Se preencher, o botão já abre a conversa com o centro.
# Se deixar vazio, a pessoa escolhe o contato na hora de enviar.
# ATENÇÃO: este arquivo fica público no GitHub.
# WHATSAPP: só números, com código do país e DDD. Ex.: 5511999999999
# ------------------------------------------------------------------
WHATSAPP_CENTRO = ""
EMAIL_CENTRO = ""

LIMITE_LINK = 3500  # acima disso o texto não vai dentro do link
BENCAO = "Que Deus o Criador Abençoe a todos os Seres de todos os Mundos"
NOMES_TIPO = {"pessoa": "Pessoa", "animal": "Animal de estimação"}

# ------------------------------------------------------------------
# VISUAL: azul e verde, as cores do cabeçalho do formulário
# ------------------------------------------------------------------
ESTILO = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp li {
    font-family: 'Inter', 'Source Sans 3', sans-serif;
}

.block-container, [data-testid="stMainBlockContainer"] {
    padding-top: 5rem;
    padding-bottom: 6rem;
}

.banner {
    border-radius: 16px;
    overflow: hidden;
    margin-bottom: 1rem;
    border: 1px solid rgba(30, 96, 145, 0.18);
    box-shadow: 0 2px 10px rgba(30, 96, 145, 0.12);
}
.banner .logo {
    background: #FFFFFF;
    text-align: center;
    padding: 0.9rem 0 0.3rem 0;
}
.banner .logo img {
    height: 130px;
    max-width: 80%;
    object-fit: contain;
}
.banner .texto {
    background: linear-gradient(135deg, #1E6091 0%, #2A9D8F 100%);
    color: #FFFFFF;
    text-align: center;
    padding: 1rem 1rem 1.1rem 1rem;
}
.banner .b1 { font-size: 1rem; font-weight: 700; line-height: 1.35; }
.banner .b2 { font-size: 1.4rem; margin: 0.2rem 0; }
.banner .b4 { font-size: 0.85rem; opacity: 0.92; line-height: 1.35; }

.pergunta {
    font-size: 1.1rem;
    font-weight: 700;
    margin: 1.2rem 0 0.6rem 0;
    color: #1E6091;
}

.secao {
    font-size: 0.8rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #1E6091;
    margin: 1.2rem 0 0.2rem 0;
    padding-bottom: 0.25rem;
    border-bottom: 2px solid rgba(42, 157, 143, 0.35);
}

.bencao {
    text-align: center;
    font-weight: 600;
    font-size: 0.95rem;
    margin: 1.5rem 0 0.5rem 0;
    color: #1E6091;
}

[data-testid="stForm"] {
    border-radius: 16px;
    border: 1px solid rgba(128, 128, 128, 0.3);
    padding: 1rem;
}

/* Campos lado a lado, mesmo no celular */
[data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: 0.5rem !important;
}
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
[data-testid="stHorizontalBlock"] > [data-testid="column"] {
    min-width: 0 !important;
    flex: 1 1 0 !important;
    width: auto !important;
}

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    font-size: 1rem;
}

/* Botões principais grandes */
[data-testid="stFormSubmitButton"] {
    width: 100%;
}
button[kind="primary"],
button[kind="primaryFormSubmit"],
[data-testid^="stBaseButton-primary"] {
    width: 100%;
    min-height: 3.2rem;
    background-color: #1E6091;
    color: #FFFFFF;
    border: none;
    border-radius: 12px;
    font-weight: 700;
    font-size: 1.05rem;
}
button[kind="primary"]:hover,
button[kind="primaryFormSubmit"]:hover,
[data-testid^="stBaseButton-primary"]:hover {
    background-color: #174B73;
    color: #FFFFFF;
    border: none;
}
</style>
"""
st.markdown(ESTILO, unsafe_allow_html=True)


# ------------------------------------------------------------------
# FUNÇÕES GERAIS
# ------------------------------------------------------------------
def hoje_brasil():
    """Data de hoje no horário de Brasília."""
    return datetime.now(timezone(timedelta(hours=-3))).date()


def marca(ativo):
    return "(X)" if ativo else "( )"


def so_digitos(texto):
    return re.sub(r"\D", "", texto or "")


def html(texto):
    st.markdown(texto, unsafe_allow_html=True)


def secao(titulo):
    html(f'<div class="secao">{titulo}</div>')


@st.cache_data(show_spinner=False)
def logo_html():
    """Logo do centro: arquivo logo-ceanom.png, na mesma pasta do app.py."""
    try:
        pasta = Path(__file__).resolve().parent
    except NameError:
        pasta = Path(".")
    try:
        dados = (pasta / "logo-ceanom.png").read_bytes()
    except OSError:
        return ""
    b64 = base64.b64encode(dados).decode()
    return (
        '<div class="logo">'
        f'<img src="data:image/png;base64,{b64}" alt="Logo do CEANoM">'
        "</div>"
    )


def botao_largo(funcao, *args, **kwargs):
    """Cria botão de largura total; se a versão não aceitar, usa o padrão."""
    for extra in ({"width": "stretch"}, {"use_container_width": True}, {}):
        try:
            return funcao(*args, **kwargs, **extra)
        except TypeError:
            continue


def campo_data(rotulo, valor):
    try:
        return st.date_input(rotulo, value=valor, format="DD/MM/YYYY")
    except TypeError:
        return st.date_input(rotulo, value=valor)


def campos_endereco():
    """Campos de endereço, iguais nos dois formulários."""
    secao("Endereço")
    via = st.radio("Rua ou Avenida", ["Rua", "Avenida"], horizontal=True, index=None)
    logradouro = st.text_input("Nome da rua ou avenida", placeholder="ex.: das Flores")
    e1, e2 = st.columns(2)
    with e1:
        numero = st.text_input("Número")
    with e2:
        apto = st.text_input("Apartamento número")
    bairro = st.text_input("Bairro")
    cidade = st.text_input("Cidade")
    e3, e4 = st.columns(2)
    with e3:
        estado = st.text_input("Estado")
    with e4:
        pais = st.text_input("País", value="Brasil")
    return {
        "via": via,
        "logradouro": logradouro.strip(),
        "numero": numero.strip(),
        "apto": apto.strip(),
        "bairro": bairro.strip(),
        "cidade": cidade.strip(),
        "estado": estado.strip(),
        "pais": pais.strip(),
    }


def validar_endereco(d):
    faltas = []
    if not d["via"]:
        faltas.append("Endereço: marque Rua ou Avenida")
    for chave, nome in [
        ("logradouro", "Nome da rua ou avenida"),
        ("numero", "Número do endereço"),
        ("bairro", "Bairro"),
        ("cidade", "Cidade"),
        ("estado", "Estado"),
        ("pais", "País"),
    ]:
        if not d[chave]:
            faltas.append(nome)
    return faltas


def validar_contato(d):
    faltas = []
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", d["email"]):
        faltas.append("E-mail para contato (confira se está completo)")
    if len(so_digitos(d["telefone"])) < 10:
        faltas.append("Número para contato com código de área")
    return faltas


# ------------------------------------------------------------------
# FORMULÁRIO DE PESSOA (modelo do centro)
# ------------------------------------------------------------------
def formulario_pessoa():
    with st.form("atendimento_pessoa"):
        secao("Atendimento")
        reiki = st.checkbox("Atividade Reiki à distância")
        data_reiki = campo_data("Data da solicitação (Reiki)", hoje_brasil())
        anom = st.checkbox("Atividade ANoM à distância")
        data_anom = campo_data("Data da solicitação (ANoM)", hoje_brasil())

        secao("Identificação")
        assistido = st.text_input("Nome completo do (a) assistido (a)")
        n1, n2 = st.columns(2)
        with n1:
            nascimento = st.text_input("Data de Nascimento", placeholder="dd/mm/aaaa")
        with n2:
            idade = st.text_input("Idade", placeholder="ex.: 45")

        endereco = campos_endereco()

        secao("Se hospitalizado(a), informar")
        hospital = st.text_input("Nome do Hospital")
        h_cidade = st.text_input("Cidade ", key="h_cidade")
        h1, h2 = st.columns(2)
        with h1:
            h_estado = st.text_input("Estado ", key="h_estado")
        with h2:
            h_pais = st.text_input("País ", key="h_pais")
        q1, q2 = st.columns(2)
        with q1:
            quarto = st.text_input("Quarto")
        with q2:
            leito = st.text_input("Leito")

        secao("Motivo e documentos")
        motivo = st.text_area(
            "Especifique claramente o motivo do pedido - explique qual é a queixa e como é",
            height=150,
        )
        laudo = st.text_area(
            "Laudo / opinião médica, por gentileza é importante colocar o diagnóstico",
            height=120,
        )

        secao("Solicitante")
        solicitante = st.text_input("Solicitante (grau de parentesco e nome completo)")
        email = st.text_input("E-mail para contato")
        telefone = st.text_input(
            "Número para contato com código de área; convencional /celular whatsapp",
            placeholder="ex.: +55 11 91234-5678",
        )

        enviado = botao_largo(st.form_submit_button, "Gerar relatório", type="primary")

    dados = {
        "reiki": reiki,
        "anom": anom,
        "data_reiki": data_reiki.strftime("%d/%m/%Y") if reiki else "",
        "data_anom": data_anom.strftime("%d/%m/%Y") if anom else "",
        "assistido": assistido.strip(),
        "nascimento": nascimento.strip(),
        "idade": idade.strip(),
        "hospital": hospital.strip(),
        "h_cidade": h_cidade.strip(),
        "h_estado": h_estado.strip(),
        "h_pais": h_pais.strip(),
        "quarto": quarto.strip(),
        "leito": leito.strip(),
        "motivo": motivo.strip(),
        "laudo": laudo.strip(),
        "solicitante": solicitante.strip(),
        "email": email.strip(),
        "telefone": telefone.strip(),
    }
    dados.update(endereco)
    return enviado, dados


def validar_pessoa(d):
    faltas = []
    if not (d["reiki"] or d["anom"]):
        faltas.append("Marque a atividade: Reiki à distância e/ou ANoM à distância")
    if not d["assistido"]:
        faltas.append("Nome completo do (a) assistido (a)")
    if not (d["nascimento"] or d["idade"]):
        faltas.append("Data de Nascimento ou Idade")
    faltas += validar_endereco(d)
    if not d["motivo"]:
        faltas.append("Motivo do pedido")
    if not d["solicitante"]:
        faltas.append("Solicitante (grau de parentesco e nome completo)")
    faltas += validar_contato(d)
    return faltas


def relatorio_pessoa(d):
    via = d["via"]
    linhas = [
        "(X) Autorizo a leitura dos dados pelos médiuns conforme Lei 13.709 (LGPD).",
        "Para Pessoas, preencha TODOS OS DADOS, conforme o modelo, na ordem solicitada, "
        "NÃO MEXER NA ESTRUTURA DO RELATÓRIO:",
        f"{marca(d['reiki'])} Atividade Reiki à distância. "
        f"Data da solicitação: {d['data_reiki']}",
        f"{marca(d['anom'])} Atividade ANoM à distância. "
        f"Data da solicitação: {d['data_anom']}",
        f"Nome completo do (a) assistido (a): {d['assistido']}",
        f"Data de Nascimento: {d['nascimento']}  Idade: {d['idade']}",
        f"Endereço: {marca(via == 'Rua')} Rua {marca(via == 'Avenida')} avenida "
        f"{d['logradouro']} Número: {d['numero']} Apartamento número: {d['apto']}",
        f"Bairro: {d['bairro']} Cidade: {d['cidade']}  Estado: {d['estado']}  "
        f"País: {d['pais']}",
        f"Se hospitalizado(a) informar – Nome do Hospital: {d['hospital']}",
        f"Cidade: {d['h_cidade']} Estado: {d['h_estado']} País: {d['h_pais']} "
        f"Quarto: {d['quarto']} Leito: {d['leito']}",
        "Especifique claramente o motivo do pedido - explique qual é a queixa e como é:",
        d["motivo"],
        "Laudo / opinião médica, por gentileza é importante colocar o diagnóstico:",
        d["laudo"],
        f"Solicitante (grau de parentesco e nome completo): {d['solicitante']}",
        f"E-mail para contato: {d['email']}",
        "Número para contato com código de área; convencional /celular whatsapp: "
        f"{d['telefone']}",
    ]
    return "\n".join(linha.rstrip() for linha in linhas)


# ------------------------------------------------------------------
# FORMULÁRIO DE ANIMAL DE ESTIMAÇÃO (igual ao anterior)
# ------------------------------------------------------------------
def formulario_animal():
    with st.form("atendimento_animal"):
        secao("Animal")
        s1, s2, s3 = st.columns(3)
        with s1:
            e_canino = st.checkbox("canino")
        with s2:
            e_felino = st.checkbox("felino")
        with s3:
            e_outro = st.checkbox("outro")
        st.caption("Se for outro animal, escreva aqui qual espécie.")
        outra_especie = st.text_input(
            "outro, qual espécie?", placeholder="ex.: coelho, ave, tartaruga"
        )

        secao("Atendimento")
        a_distancia = st.checkbox(
            "Atividade ANoM São Francisco de Assis à distância", value=True
        )
        data_sol = campo_data("Data da solicitação", hoje_brasil())

        secao("Identificação")
        responsavel = st.text_input("Nome completo do Responsável")
        nome_animal = st.text_input("Nome completo do animal")
        n1, n2 = st.columns(2)
        with n1:
            nascimento = st.text_input("Data de Nascimento", placeholder="dd/mm/aaaa")
        with n2:
            idade = st.text_input("Idade", placeholder="ex.: 3 anos")

        endereco = campos_endereco()

        secao("Se hospitalizado(a), informar")
        hospital = st.text_input("Nome do Hospital/Clínica Veterinária")
        h_cidade = st.text_input("Cidade ", key="h_cidade")
        h1, h2 = st.columns(2)
        with h1:
            h_estado = st.text_input("Estado ", key="h_estado")
        with h2:
            h_pais = st.text_input("País ", key="h_pais")
        st.caption("Caso houver:")
        q1, q2 = st.columns(2)
        with q1:
            quarto = st.text_input("Quarto")
        with q2:
            leito = st.text_input("Leito")

        secao("Motivo e documentos")
        motivo = st.text_area(
            "Especifique claramente o motivo do pedido - explique", height=150
        )
        laudo = st.text_area(
            "Laudo ou opinião médica veterinária, é importante o diagnóstico caso tenhas",
            height=120,
        )
        exames = st.text_area("Exames realizados", height=100)

        secao("Solicitante")
        solicitante = st.text_input("Solicitante (nome)")
        email = st.text_input("E-mail para contato")
        telefone = st.text_input(
            "Número para contato com código de área; convencional/celular whatsapp",
            placeholder="ex.: +55 11 91234-5678",
        )

        enviado = botao_largo(st.form_submit_button, "Gerar relatório", type="primary")

    dados = {
        "a_distancia": a_distancia,
        "data": data_sol.strftime("%d/%m/%Y"),
        "canino": e_canino,
        "felino": e_felino,
        "outro": e_outro,
        "outra_especie": outra_especie.strip(),
        "responsavel": responsavel.strip(),
        "animal": nome_animal.strip(),
        "nascimento": nascimento.strip(),
        "idade": idade.strip(),
        "hospital": hospital.strip(),
        "h_cidade": h_cidade.strip(),
        "h_estado": h_estado.strip(),
        "h_pais": h_pais.strip(),
        "quarto": quarto.strip(),
        "leito": leito.strip(),
        "motivo": motivo.strip(),
        "laudo": laudo.strip(),
        "exames": exames.strip(),
        "solicitante": solicitante.strip(),
        "email": email.strip(),
        "telefone": telefone.strip(),
    }
    dados.update(endereco)
    return enviado, dados


def validar_animal(d):
    faltas = []
    if not d["a_distancia"]:
        faltas.append("Marque: Atividade ANoM São Francisco de Assis à distância")
    marcadas = [d["canino"], d["felino"], d["outro"]]
    if sum(marcadas) == 0:
        faltas.append("Marque canino, felino ou outro")
    if sum(marcadas) > 1:
        faltas.append("Marque apenas uma espécie (canino, felino ou outro)")
    if d["outro"] and not d["outra_especie"]:
        faltas.append("Se outro, qual espécie?")
    if d["outra_especie"] and not d["outro"]:
        faltas.append("Marque 'outro' para informar a espécie")
    if not d["responsavel"]:
        faltas.append("Nome completo do Responsável")
    if not d["animal"]:
        faltas.append("Nome completo do animal")
    if not (d["nascimento"] or d["idade"]):
        faltas.append("Data de Nascimento ou Idade")
    faltas += validar_endereco(d)
    if not d["motivo"]:
        faltas.append("Motivo do pedido")
    if not d["solicitante"]:
        faltas.append("Solicitante (nome)")
    faltas += validar_contato(d)
    return faltas


def relatorio_animal(d):
    via = d["via"]
    linhas = [
        "🔵 *CEANoM - Centro Espiritualista Arquitetos do Novo Mundo* 🟢",
        "",
        "⚪✨🐾",
        "",
        "Formulário de Atendimento",
        "",
        "Atividade ANoM São Francisco de Assis - pets. Formulário a ser preenchido.",
        "(X ) Autorizo a leitura dos dados pelos médiuns conforme Lei 13.709 (LGPD).",
        "Para animais de estimação, preencha TODOS OS DADOS, na ordem solicitada,",
        "NÃO MEXER NA ESTRUTURA DO RELATÓRIO:",
        f"{marca(d['a_distancia'])} Atividade ANoM São Francisco de Assis à distância. "
        f"Data da solicitação: {d['data']}",
        f"{marca(d['canino'])} canino {marca(d['felino'])} felino "
        f"{marca(d['outro'])} outro, qual espécie? {d['outra_especie']}",
        f"Nome completo do Responsável: {d['responsavel']}",
        f"Nome completo do animal: {d['animal']}",
        f"Data de Nascimento: {d['nascimento']}  Idade: {d['idade']}",
        f"Endereço: {marca(via == 'Rua')} Rua {marca(via == 'Avenida')} Avenida "
        f"{d['logradouro']} Número: {d['numero']} Apartamento número: {d['apto']}",
        f"Bairro: {d['bairro']} Cidade: {d['cidade']}  Estado: {d['estado']}  "
        f"País: {d['pais']}",
        "Se hospitalizado(a) informar – Nome do Hospital/Clínica Veterinária: "
        f"{d['hospital']}",
        f"Cidade: {d['h_cidade']} Estado: {d['h_estado']} País: {d['h_pais']} "
        f"Caso houver: Quarto: {d['quarto']} Leito: {d['leito']}",
        "Especifique claramente o motivo do pedido - explique:",
        d["motivo"],
        "",
        "Laudo ou opinião médica veterinária, é importante o diagnóstico caso tenhas:",
        d["laudo"],
        "",
        "Exames realizados:",
        d["exames"],
        "",
        f"Solicitante (nome): {d['solicitante']}",
        f"E-mail para contato: {d['email']}",
        "Número para contato com código de área; convencional/celular whatsapp: "
        f"{d['telefone']}",
        "",
        f"'{BENCAO}'",
    ]
    return "\n".join(linha.rstrip() for linha in linhas)


# ------------------------------------------------------------------
# ENTRADA: boas-vindas e autorização
# ------------------------------------------------------------------
corpo_banner = (
    '<div class="texto">'
    '<div class="b1">'
    "🔵 CEANoM - Centro Espiritualista Arquitetos do Novo Mundo 🟢"
    "</div>"
    '<div class="b2">⚪✨🐾</div>'
    '<div class="b4">Atividade ANoM São Francisco de Assis. '
    "Formulário a ser preenchido.</div>"
    "</div>"
)
html('<div class="banner">' + logo_html() + corpo_banner + "</div>")

st.caption(
    "Este formulário não grava as informações em nenhum banco de dados. "
    "Elas só seguem para o centro quando você envia o relatório no final."
)

aceite = st.checkbox(
    "Autorizo a leitura dos dados pelos médiuns conforme Lei 13.709 (LGPD)."
)
if not aceite:
    st.warning("Marque a autorização acima para continuar.")
    st.stop()

# ------------------------------------------------------------------
# ESCOLHA: pessoa ou animal de estimação
# ------------------------------------------------------------------
tipo = st.session_state.get("tipo")
if tipo is None:
    html('<div class="pergunta">O atendimento é para:</div>')
    b1, b2 = st.columns(2)
    with b1:
        if botao_largo(st.button, "🧑 Pessoa", type="primary", key="btn_pessoa"):
            st.session_state["tipo"] = "pessoa"
            st.rerun()
    with b2:
        if botao_largo(
            st.button, "🐾 Animal de estimação", type="primary", key="btn_animal"
        ):
            st.session_state["tipo"] = "animal"
            st.rerun()
    st.stop()

t1, t2 = st.columns([3, 2])
with t1:
    st.markdown(f"**Atendimento para: {NOMES_TIPO[tipo]}**")
with t2:
    if st.button("Trocar", key="trocar"):
        st.session_state.pop("tipo", None)
        st.session_state.pop("relatorio", None)
        st.rerun()

# ------------------------------------------------------------------
# DESENVOLVIMENTO: o formulário do tipo escolhido
# ------------------------------------------------------------------
if tipo == "pessoa":
    enviado, dados = formulario_pessoa()
else:
    enviado, dados = formulario_animal()

if enviado:
    faltas = validar_pessoa(dados) if tipo == "pessoa" else validar_animal(dados)
    if faltas:
        st.session_state.pop("relatorio", None)
        st.error("Falta preencher:\n\n" + "\n".join(f"- {f}" for f in faltas))
    else:
        st.session_state["relatorio"] = (
            relatorio_pessoa(dados) if tipo == "pessoa" else relatorio_animal(dados)
        )

# ------------------------------------------------------------------
# SAÍDA: relatório pronto para enviar
# ------------------------------------------------------------------
if "relatorio" in st.session_state:
    texto = st.session_state["relatorio"]
    st.success(
        "Relatório pronto! O pedido só é registrado quando você enviar "
        "ao centro por um dos botões abaixo."
    )
    st.markdown("**Confira o relatório:**")
    try:
        st.code(texto, language=None, wrap_lines=True)
    except TypeError:
        st.code(texto, language=None)
    st.caption(
        "Se mudar algo no formulário, toque de novo em Gerar relatório "
        "antes de enviar."
    )

    numero_zap = so_digitos(WHATSAPP_CENTRO)
    zap_com_texto = f"https://wa.me/{numero_zap}?text={quote(texto, safe='')}"
    assunto = quote("Formulário de Atendimento - CEANoM", safe="")
    mail_com_texto = (
        f"mailto:{EMAIL_CENTRO}?subject={assunto}&body={quote(texto, safe='')}"
    )
    texto_no_link = True

    if len(zap_com_texto) <= LIMITE_LINK:
        link_zap = zap_com_texto
    else:
        texto_no_link = False
        link_zap = f"https://wa.me/{numero_zap}" if numero_zap else None

    if len(mail_com_texto) <= LIMITE_LINK:
        link_email = mail_com_texto
    else:
        texto_no_link = False
        link_email = f"mailto:{EMAIL_CENTRO}?subject={assunto}"

    if link_zap:
        botao_largo(st.link_button, "Enviar por WhatsApp", link_zap, type="primary")
    botao_largo(st.link_button, "Enviar por e-mail", link_email)
    botao_largo(
        st.download_button,
        "Baixar relatório (.txt)",
        data=texto,
        file_name="formulario-atendimento-ceanom.txt",
        mime="text/plain",
    )

    if texto_no_link:
        st.caption(
            "Antes de enviar, confira se o texto aparece completo, até a última linha. "
            "Se vier cortado, toque no ícone de copiar no quadro acima e cole na conversa."
        )
    else:
        st.info(
            "O relatório é longo para ir dentro do botão. Toque no ícone de copiar "
            "no canto do quadro acima, abra o WhatsApp ou o e-mail e cole o texto."
        )
    st.caption(
        "Se tiver fotos ou PDFs de laudos e exames, anexe na própria conversa "
        "do WhatsApp ou no e-mail, junto com o relatório."
    )

    html(f'<div class="bencao">{BENCAO}</div>')

    if st.button("Limpar tudo e começar de novo"):
        st.session_state.clear()
        st.rerun()

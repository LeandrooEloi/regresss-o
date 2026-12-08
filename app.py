import datetime as dt
from pathlib import Path

import altair as alt
import joblib
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="BikeCast · Demanda de bicicletas", page_icon="🚲", layout="wide")

ESTACOES = {12: "Inverno", 1: "Inverno", 2: "Inverno", 3: "Primavera", 4: "Primavera", 5: "Primavera",
            6: "Verão", 7: "Verão", 8: "Verão", 9: "Outono", 10: "Outono", 11: "Outono"}
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
CEU = {"Nublado": 0.2, "Normal": 0.5, "Sol": 0.8}
COR, DESTAQUE, APAGADO = "#2DD4BF", "#FBBF24", "#8B9BB8"

ESTILO = """
<style>
.block-container {padding-top: 2.2rem; padding-bottom: 2rem; max-width: 1180px;}
.topo {display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:.6rem;
       border-bottom:1px solid #1F2B45; padding-bottom:1rem; margin-bottom:1.2rem;}
.marca {font-size:1.7rem; font-weight:700; letter-spacing:-.02em; line-height:1.1;}
.marca span {color:#2DD4BF;}
.sub {color:#8B9BB8; font-size:.9rem; margin-top:.25rem;}
.chip {border:1px solid #263552; border-radius:999px; padding:.35rem .85rem; font-size:.82rem; color:#B7C4DA;}
.cartoes {display:grid; grid-template-columns:1.5fr 1fr 1fr 1fr; gap:.8rem; margin-bottom:1.4rem;}
.cartao {background:#111A2E; border:1px solid #1F2B45; border-radius:14px; padding:1rem 1.15rem;}
.cartao.principal {background:linear-gradient(135deg,#0F3B40 0%,#111A2E 75%); border-color:#1D5C5A;}
.rotulo {color:#8B9BB8; font-size:.72rem; text-transform:uppercase; letter-spacing:.08em;}
.valor {font-size:1.75rem; font-weight:700; line-height:1.25; margin-top:.3rem; white-space:nowrap;}
.principal .valor {font-size:2.6rem; color:#5EEAD4;}
.nota {color:#8B9BB8; font-size:.8rem; margin-top:.15rem;}
@media (max-width: 900px) {.cartoes {grid-template-columns:1fr 1fr;}}
</style>
"""
st.markdown(ESTILO, unsafe_allow_html=True)

# evita que o tradutor do navegador altere os textos, que já estão em português
components.html("<script>const h=window.parent.document.documentElement;"
                "h.lang='pt-BR';h.setAttribute('translate','no');</script>", height=0)


@st.cache_resource
def carregar():
    return joblib.load(Path(__file__).parent / "modelo_bicicletas.joblib")


def num(valor, casas=0):
    return f"{valor:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


art = carregar()
clima, radiacao, metricas = art["clima_mes"], art["radiacao"], art["metricas"]

# ---------- controles ----------
with st.sidebar:
    st.markdown("### Cenário")
    data = st.date_input("Data", dt.date(2018, 5, 16), format="DD/MM/YYYY")
    hora = st.slider("Hora do dia", 0, 23, 18, format="%dh")
    feriado = st.toggle("Feriado")
    ceu = st.segmented_control("Céu", list(CEU), default="Normal") or "Normal"

    mes = data.month
    tipico = clima.loc[mes]
    st.markdown("### Clima")
    temperatura = st.slider("Temperatura (°C)", -18, 40, int(round(tipico["temperatura"])), key=f"t{mes}")
    umidade = st.slider("Umidade (%)", 0, 100, int(tipico["umidade"]), key=f"u{mes}")
    chuva = st.slider("Chuva (mm na hora)", 0.0, 35.0, 0.0, 0.5)
    with st.expander("Vento e neve"):
        vento = st.slider("Vento (m/s)", 0.0, 8.0, float(round(tipico["vento"], 1)), key=f"v{mes}")
        neve = st.slider("Neve acumulada (cm)", 0.0, 9.0, 0.0, 0.5)

# ---------- previsão das 24 horas ----------
horas = np.arange(24)
dia_semana = data.weekday()
entrada = pd.DataFrame({
    "temperatura": temperatura, "umidade": umidade, "vento": vento,
    "visibilidade": tipico["visibilidade"],
    "radiacao": [radiacao.loc[(mes, h), CEU[ceu]] if (mes, h) in radiacao.index else 0.0 for h in horas],
    "chuva": chuva, "neve": neve, "feriado": int(feriado), "fim_de_semana": int(dia_semana >= 5),
    "hora": horas, "estacao": ESTACOES[mes], "mes": mes, "dia_semana": dia_semana,
})[art["colunas"]]
previsao = np.clip(art["modelo"].predict(entrada), 0, None)
curva = pd.DataFrame({
    "hora": horas,
    "previsao": previsao.round(),
    "minimo": (np.clip(np.sqrt(previsao) + art["faixa"][0], 0, None) ** 2).round(),
    "maximo": ((np.sqrt(previsao) + art["faixa"][1]) ** 2).round(),
})
curva["rotulo"] = curva["hora"].map("{:02d}h".format)
agora = curva.iloc[hora]
pico = curva.loc[curva["previsao"].idxmax()]

# ---------- cabeçalho e cartões ----------
st.markdown(f"""
<div class="topo">
  <div>
    <div class="marca">Bike<span>Cast</span></div>
    <div class="sub">Previsão de demanda do sistema de bicicletas compartilhadas de Seul</div>
  </div>
  <div class="chip">{data:%d/%m/%Y} · {DIAS[dia_semana]} · {ESTACOES[mes]}{" · feriado" if feriado else ""}</div>
</div>
<div class="cartoes">
  <div class="cartao principal">
    <div class="rotulo">Demanda prevista às {hora:02d}h</div>
    <div class="valor">{num(agora.previsao)}</div>
    <div class="nota">bicicletas alugadas</div>
  </div>
  <div class="cartao">
    <div class="rotulo">Faixa provável</div>
    <div class="valor">{num(agora.minimo)}–{num(agora.maximo)}</div>
    <div class="nota">acerto de {art["cobertura"]:.0%} no teste</div>
  </div>
  <div class="cartao">
    <div class="rotulo">Pico do dia</div>
    <div class="valor">{pico.rotulo}</div>
    <div class="nota">{num(pico.previsao)} bicicletas</div>
  </div>
  <div class="cartao">
    <div class="rotulo">Total no dia</div>
    <div class="valor">{num(curva.previsao.sum())}</div>
    <div class="nota">soma das 24 horas</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ---------- gráfico e detalhes ----------
aba_previsao, aba_modelo = st.tabs(["Ao longo do dia", "Sobre o modelo"])

with aba_previsao:
    x = alt.X("hora:Q", title=None, scale=alt.Scale(domain=[0, 23]),
              axis=alt.Axis(values=list(range(0, 24, 2)), labelExpr="datum.value + 'h'", grid=False))
    base = alt.Chart(curva).encode(x=x)
    dicas = [alt.Tooltip("rotulo:N", title="Hora"), alt.Tooltip("previsao:Q", title="Previsão"),
             alt.Tooltip("minimo:Q", title="Mínimo provável"), alt.Tooltip("maximo:Q", title="Máximo provável")]
    faixa = base.mark_area(color=COR, opacity=.14, interpolate="monotone").encode(
        y=alt.Y("minimo:Q", title=None), y2="maximo:Q")
    linha = base.mark_line(color=COR, strokeWidth=3, interpolate="monotone").encode(y="previsao:Q")
    pontos = base.mark_circle(color=COR, size=45, opacity=1).encode(y="previsao:Q", tooltip=dicas)
    marcada = alt.Chart(curva.iloc[[hora]]).encode(x=x)
    guia = marcada.mark_rule(color=DESTAQUE, strokeDash=[4, 4]).encode()
    alvo = marcada.mark_circle(color=DESTAQUE, size=190, opacity=1).encode(y="previsao:Q", tooltip=dicas)
    grafico = ((faixa + guia + linha + pontos + alvo)
               .properties(height=340, background="transparent")
               .configure_view(strokeWidth=0)
               .configure_axis(labelColor=APAGADO, gridColor="#1F2B45", domain=False, ticks=False,
                               labelFontSize=12, labelPadding=8))
    st.altair_chart(grafico, width="stretch", theme=None)
    st.caption("Linha: previsão · área: faixa provável · ponto amarelo: hora escolhida. "
               "O clima informado vale para o dia todo; só a hora e o sol variam.")

with aba_modelo:
    a, b, c, d = st.columns(4)
    a.metric("Algoritmo", metricas["modelo"])
    b.metric("R² no teste", num(metricas["R2"], 2))
    c.metric("Erro médio (MAE)", num(metricas["MAE"]))
    d.metric("Média real por hora", num(metricas["media_real"]))
    st.markdown(
        "**Dados:** Seoul Bike Sharing Demand (UCI Machine Learning Repository, CC BY 4.0), "
        "de dezembro de 2017 a novembro de 2018.\n\n"
        "**Limitações:** um único ano, uma única cidade e total da cidade, não por estação.")

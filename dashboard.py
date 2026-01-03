import pandas as pd
import streamlit as st

# ================== CONFIG DO SITE ==================
st.set_page_config(
    page_title="Painel do Supermercado",
    layout="wide"
)

st.markdown("## 🏪 Painel Diário do Supermercado")
st.caption("Visão rápida para tomada de decisão")

# ================== CARREGAR DADOS (CSV) ==================
df = pd.read_csv("movimento_supermercado.csv")
df["data_movimento"] = pd.to_datetime(df["data_movimento"]).dt.date

# ================== FILTRO DE PERÍODO ==================
st.sidebar.title("📅 Período")

data_min = df["data_movimento"].min()
data_max = df["data_movimento"].max()

periodo = st.sidebar.date_input(
    "Selecione o período",
    value=(data_min, data_max),
    min_value=data_min,
    max_value=data_max
)

df = df[
    (df["data_movimento"] >= periodo[0]) &
    (df["data_movimento"] <= periodo[1])
]

# ================== KPIs ==================
faturamento = df["valor_total"].sum()
tickets = df["ticket_id"].nunique()
ticket_medio = faturamento / tickets if tickets else 0

colaboradores = df["colaboradores_ativos"].max()
fat_colab = faturamento / colaboradores if colaboradores else 0

estoque_total = df["valor_estoque"].sum()
giro = (faturamento * 0.75) / estoque_total if estoque_total else 0

# ================== SITUAÇÃO DO DIA ==================
st.subheader("🧭 Situação do Dia")

status = "🟢 Estável"
if giro < 1:
    status = "🔴 Atenção"

dep_fat = df.groupby("departamento")["valor_total"].sum()

st.info(
    f"**Situação geral:** {status}\n\n"
    f"- 💰 Faturamento no período: **R$ {faturamento:,.2f}**\n"
    f"- 📦 Departamento líder: **{dep_fat.idxmax()}**\n"
    f"- ⚠️ Departamento com menor desempenho: **{dep_fat.idxmin()}**"
)

# ================== KPIs VISUAIS ==================
st.subheader("📊 Indicadores Principais")

c1, c2, c3, c4 = st.columns(4)
c1.metric("💰 Faturamento", f"R$ {faturamento:,.2f}")
c2.metric("🧾 Ticket Médio", f"R$ {ticket_medio:,.2f}")
c3.metric("👥 Faturamento / Colaborador", f"R$ {fat_colab:,.2f}")
c4.metric("🔁 Giro de Estoque", f"{giro:.2f}x")

# ================== INSIGHTS ==================
st.subheader("📌 O que está acontecendo")

st.markdown(
    f"""
- 📉 O departamento **{dep_fat.idxmin()}** está abaixo do desempenho esperado  
- 📈 **{dep_fat.idxmax()}** sustenta a maior parte do faturamento  
- ❄️ Existem itens com baixo giro no estoque  
- ✅ O ticket médio está em **R$ {ticket_medio:,.2f}**
"""
)

# ================== RECOMENDAÇÕES ==================
st.subheader("✅ O que fazer agora")

st.markdown(
    """
- Reforçar ações comerciais no departamento com menor faturamento  
- Criar promoções para itens de baixo giro  
- Priorizar compra dos itens líderes  
- Avaliar redução de estoque parado
"""
)

# ================== GRÁFICOS ==================
st.subheader("📈 Apoio Visual")

colg1, colg2 = st.columns(2)

with colg1:
    st.markdown("**Faturamento por Departamento**")
    st.bar_chart(dep_fat)

with colg2:
    st.markdown("**Itens com menor saída**")
    bottom = df.groupby("produto")["quantidade"].sum().sort_values().head(5)
    st.bar_chart(bottom)

# ================== CHAT PLUS ==================
st.divider()
st.subheader("🔒 Consultor Digital (Plano Plus)")
st.caption("Análises avançadas sob demanda")

pergunta = st.text_input("Digite sua pergunta (exclusivo plano Plus)")

if pergunta:
    pergunta = pergunta.lower()

    if "faturamento" in pergunta:
        st.success(
            f"💰 O faturamento do período foi **R$ {faturamento:,.2f}**. "
            f"O departamento **{dep_fat.idxmax()}** concentra a maior parte da receita."
        )

    elif "encalhado" in pergunta or "menos vendido" in pergunta:
        itens = (
            df.groupby("produto")["quantidade"]
            .sum()
            .sort_values()
            .head(3)
            .index
        )
        st.success(
            f"❄️ Itens com menor saída: **{', '.join(itens)}**. "
            "Recomenda-se promoção ou revisão do mix."
        )

    elif "melhorar" in pergunta or "sugestão" in pergunta:
        st.success(
            "📊 Recomenda-se focar no departamento com menor desempenho, "
            "reduzir estoque parado e estimular venda cruzada."
        )

    else:
        st.warning(
            "❓ Pergunta não reconhecida. Exemplos:\n"
            "- Como foi o faturamento?\n"
            "- Quais itens estão encalhados?\n"
            "- O que posso melhorar?"
        )

# ================== DADOS DETALHADOS ==================
with st.expander("📋 Ver dados detalhados"):
    st.dataframe(df)

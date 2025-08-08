import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="Simulador Home Equity vs Consórcio", layout="wide")
st.title("📊 Simulador de Home Equity x Consórcio")

st.markdown("""
Este simulador ajuda você a comparar as opções de crédito via **Home Equity** e **Consórcio**.  
Veja qual alternativa pode gerar mais economia e menor custo total ao longo do tempo.
""")

# ----------------------------------
# PARÂMETROS
# ----------------------------------
col_input1, col_input2 = st.columns(2)

with col_input1:
    st.subheader("🏠 Home Equity")
    valor_emprestimo = st.number_input("Valor do crédito (R$)", value=500_000.00, step=1000.0, format="%.2f", help="Valor total que será emprestado usando seu imóvel como garantia.")
    prazo_meses = st.number_input("Prazo (meses)", value=240, step=12, help="Quantidade de meses para pagar o empréstimo.")
    taxa_juros_anual = st.number_input("Taxa de Juros Efetiva Anual (%)", value=16.0, step=0.1, help="Taxa de juros anual do financiamento.") / 100

with col_input2:
    st.subheader("👥 Consórcio")
    valor_carta = st.number_input("Valor da carta de crédito (R$)", value=500_000.00, step=1000.0, format="%.2f", help="Valor da carta de crédito oferecida pelo consórcio.")
    prazo_consorcio = st.number_input("Prazo do consórcio (meses)", value=180, step=12, help="Quantidade de meses para quitar o consórcio.")
    taxa_adm = st.number_input("Taxa de administração total (%)", value=20.0, step=0.5, help="Taxa cobrada pela administradora do consórcio.") / 100
    fundo_reserva = st.number_input("Fundo de reserva (%)", value=2.0, step=0.5, help="Valor reservado para despesas extraordinárias do grupo.") / 100

# ----------------------------------
# FUNÇÕES
# ----------------------------------
def calcular_sac(valor, meses, taxa_anual):
    saldo = valor
    amortizacao = valor / meses
    taxa_mensal = (1 + taxa_anual) ** (1/12) - 1
    tabela = []

    for m in range(1, meses + 1):
        juros = saldo * taxa_mensal
        parcela = amortizacao + juros
        saldo -= amortizacao
        tabela.append([m, amortizacao, juros, parcela, max(saldo, 0)])
    return pd.DataFrame(tabela, columns=["Mês", "Amortização", "Juros", "Parcela", "Saldo Devedor"])

def calcular_consorcio(valor, meses, taxa_adm, fundo_reserva):
    taxa_total = taxa_adm + fundo_reserva
    parcela = valor / meses + (valor * taxa_total) / meses
    tabela = [[m + 1, parcela] for m in range(meses)]
    return pd.DataFrame(tabela, columns=["Mês", "Parcela"])

# ----------------------------------
# CÁLCULOS
# ----------------------------------
df_home = calcular_sac(valor_emprestimo, prazo_meses, taxa_juros_anual)
df_consorcio = calcular_consorcio(valor_carta, prazo_consorcio, taxa_adm, fundo_reserva)

custo_total_home = df_home["Parcela"].sum()
custo_total_consorcio = df_consorcio["Parcela"].sum()


# ----------------------------------
# VISUALIZAÇÃO
# ----------------------------------
st.subheader("📈 Comparativo Visual das Parcelas")

tab1, tab2 = st.columns(2)

with tab1:
    st.metric("💰 Custo total Home Equity", f"R$ {custo_total_home:,.2f}")
    st.metric("💸 Custo total Consórcio", f"R$ {custo_total_consorcio:,.2f}")
    

with tab2:
    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(x=df_home["Mês"], y=df_home["Parcela"], mode='lines', name='Home Equity'))
    fig_line.add_trace(go.Scatter(x=df_consorcio["Mês"], y=df_consorcio["Parcela"], mode='lines', name='Consórcio'))
    fig_line.update_layout(title="📉 Evolução das Parcelas Mensais", xaxis_title="Mês", yaxis_title="Valor da Parcela (R$)")
    st.plotly_chart(fig_line, use_container_width=True)

# ----------------------------------
# FLUXO DE CAIXA - HOME EQUITY
# ----------------------------------
with st.expander("📋 Ver Fluxo de Caixa Detalhado - Home Equity"):
    st.dataframe(df_home.style.format({"Amortização": "R$ {:,.2f}", "Juros": "R$ {:,.2f}",
                                       "Parcela": "R$ {:,.2f}", "Saldo Devedor": "R$ {:,.2f}"}), use_container_width=True)

# ----------------------------------
# GLOSSÁRIO FINANCEIRO
# ----------------------------------
with st.expander("📘 Glossário de Termos Financeiros"):
    st.markdown("""
- **Home Equity:** Empréstimo com garantia de imóvel.
- **Consórcio:** Compra parcelada em grupo sem juros, mas com taxas.
- **CET (Custo Efetivo Total):** Soma de todos os encargos envolvidos no financiamento.
- **Amortização:** Parte da parcela que reduz o saldo da dívida.
- **Saldo devedor:** Valor que ainda falta pagar do empréstimo.
- **Taxa de administração:** Cobrança pela gestão do consórcio.
- **Fundo de reserva:** Valor para cobrir inadimplência ou despesas imprevistas do grupo.
    """)


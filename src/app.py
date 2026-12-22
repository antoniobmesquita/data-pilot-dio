import streamlit as st
from src.metricas import * 
import pandas as pd
import plotly.express as px
from src.llm import *

@st.cache_data
def carregar_dados():
    return pd.read_csv("./data_processed/sales_clean.csv", sep=";", decimal=",")

def painel():
    

    df = carregar_dados()

    with st.sidebar:
        st.subheader(":material/tune: Controle")
        st.caption("Filtre a visualização")
        categorias = st.pills(
            "Categorias",
            sorted(df['categoria'].unique()),
            selection_mode = "multi",
            width = "stretch",
            key = "categories"
        )
    df_filtrado = df[df['categoria'].isin(categorias)] if categorias else df
   
    dados_receita_mensal = receita_mensal(df_filtrado)

    with st.container(horizontal = True, horizontal_alignment = "distribute", vertical_alignment = "center"):
        with st.container(gap="xxsmall"):
            st.title(":material/space_dashboard: :violet[DataPilot]", anchor = False)
            st.caption("Visão consolidada por categoria e periodo")
        st.badge("Painel de vendas", icon=":material/space_dashboard:", color="violet")

    st.space("small")

    painel_de_receita, painel_secundario = st.columns([1.65,1])

    painel_de_receita.metric(':violet-badge[:material/paid: Receita total]', 
                             f'R$ {receita_total(df_filtrado):,.2f}',
                             border = True,
                             height = 280,
                             chart_data = dados_receita_mensal['receita'],
                             chart_type = "area",
                             delta_color= "violet"
                             )
    with painel_secundario:
        st.metric(':blue-badge[:material/receipt_long: Pedidos]', 
                  total_pedidos(df_filtrado),
                  border = True,
                  height = 132)
        st.metric(":green-badge[:material/analytics: Ticket médio]", 
                  f'R$ {ticket_medio(df_filtrado):,.2f}',
                  border = True,
                  height = 132)


    st.space("small")


    fig = px.line(dados_receita_mensal, x='mes', y='receita', markers= True)
    fig.update_traces(
        line={"color": "#cba6f7", "width": 3},
        marker={"color": "#b4befe", "size": 7},
        fill = "tozeroy",
        fillcolor= "rgba(203, 166, 247, 0.08)"
    )
    fig.update_layout(
        height = 300,
        margin = {"l": 20, "r": 20, "t": 20, "b" : 16},
        hovermode = "x unified",
        xaxis_title =None,
        yaxis_title =None
    )
    fig.update_yaxes(tickprefix = "R$ ", tickformat = "~s")
    
    

    with st.container(border= True):
        with st.container(horizontal = True, horizontal_alignment = "distribute", vertical_alignment = "center"):
            st.subheader(":material/show_chart: Receita por mês")
            st.badge("Mensal", color="blue")
        st.plotly_chart(
            fig,
            width = "stretch",
            config = {"displayModeBar": False, "scrollZoom": False}
        )

    dados_receita_cidade = receita_cidades(df_filtrado)

    fig_cidade = px.bar(
    dados_receita_cidade, x='cidade', y = 'receita',
    title= 'Receita por cidade'
    )

    fig_cidade.update_layout(
            height = 300,
            margin = {"l": 20, "r": 20, "t": 20, "b" : 16},
            hovermode = "x unified",
            xaxis_title =None,
            yaxis_title =None
        )
    fig_cidade.update_yaxes(tickprefix = "R$ ", tickformat = "~s")

    with st.container(border=True):
        st.subheader(":material/location_city: Receita por cidade")
        st.plotly_chart(
            fig_cidade,
            width="stretch",
            config={"displayModeBar": False, "scrollZoom": False}
        )
    dados_receita_canal = receita_canal(df_filtrado)

    fig_canal = px.bar(
    dados_receita_canal, x='canal', y = 'receita',
    title= 'Receita por canal'
    )

    fig_canal.update_layout(
            height = 300,
            margin = {"l": 20, "r": 20, "t": 20, "b" : 16},
            hovermode = "x unified",
            xaxis_title =None,
            yaxis_title =None
        )
    fig_canal.update_yaxes(tickprefix = "R$ ", tickformat = "~s")

    with st.container(border=True):
            st.subheader(":material/location_city: Receita por canal")
            st.plotly_chart(
                fig_canal,
                width="stretch",
                config={"displayModeBar": False, "scrollZoom": False}
            )
    top = top_produtos(df_filtrado)

    fig_top = px.bar(top, x='quantidade', y='produto', orientation='h', text='quantidade')
    fig_top.update_yaxes(autorange="reversed", title=None)
    fig_top.update_xaxes(title=None)
    fig_top.update_layout(height=380, margin={"l": 20, "r": 20, "t": 20, "b": 16})

    with st.container(border=True):
        st.subheader(":material/trophy: Produtos mais vendidos")
        st.plotly_chart(fig_top, width="stretch", config={"displayModeBar": False})

        st.dataframe(
        top,
        hide_index=True,
        column_config={
            "produto": "Produto",
            "quantidade": "Unidades",
            "receita": st.column_config.NumberColumn("Receita", format="R$ %.2f"),
        },
    )
 
def data_chat():

    st.markdown(
    """
    <style>
    [data-testid="stChatMessage"] p {font-size: 1.5rem; line-height: 1.7;}
    [data-testid="stChatInput"] textarea {font-size: 1.1rem;}
    </style>
    """,
    unsafe_allow_html=True
    )

    st.title(":material/forum: :violet[Converse com os dados]", anchor=False)
    st.caption("Pergunte sobre os indicadores calculados no painel")

    messages = st.session_state.setdefault("data_chat_messages", [])

    for message in messages:
        with st.chat_message(message["role"], avatar=message.get("avatar")):
            st.write(message['content'])

    if question:= st.chat_input("Faça uma pergunta sobre os dados", submit_mode='disable'):
        messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant", avatar=":material/robot_2:"):
            with st.spinner("consultando os dados"):
                answer = ask_openrouter(question, carregar_dados())
            st.write(answer)
        messages.append({"role": "assistant", "content": answer, "avatar": ":material/robot_2:"})


def main():
    st.set_page_config(
        page_title="DataPilot",
        page_icon=":material/analytics:",
        layout="wide"
    )

    pagina = st.navigation([
        st.Page(painel, title="Painel", icon=":material/space_dashboard:", default=True),
        st.Page(data_chat, title="Converse com os dados", icon=":material/forum:"),
    ])
    pagina.run()
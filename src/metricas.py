import pandas as pd

df = pd.read_csv("./data_processed/sales_clean.csv", sep=";", decimal=",")

df.head()

def pedidos_concluidos(df):
    return df[df['status'] == 'concluido'].copy()


def receita_total(df):
    validos = pedidos_concluidos(df)
    return float(validos['receita'].sum())

def total_pedidos(df):
    return pedidos_concluidos(df)['pedido_id'].nunique()

def produtos_vendidos(df):
    return int(pedidos_concluidos(df)['quantidade'].sum())

def clientes_unicos(df):
    return pedidos_concluidos(df)['cliente_id'].nunique()

def ticket_medio(df):
    pedidos = total_pedidos(df)

    if pedidos == 0:
        return 0.0

    return receita_total(df) / pedidos

def taxa_cancelamento(df):
    total = df['pedido_id'].nunique()
    cancelados = df.loc[
        df['status'] == 'cancelado', 'pedido_id'
    ].nunique()

    return (cancelados / total * 100) if total else 0.0

def receita_mensal(df):
    validos = pedidos_concluidos(df)
    return(
        validos.groupby('mes', as_index= False)['receita']
        .sum()
        .sort_values('mes')
    )

def receita_cidades(df):
    validos = pedidos_concluidos(df)
    return (validos.groupby('cidade')['receita'].sum().sort_values(ascending=False).reset_index())

def receita_canal(df):
    validos = pedidos_concluidos(df)
    return (validos.groupby('canal')['receita'].sum().sort_values(ascending=False).reset_index())

def top_produtos(df):
    validos = pedidos_concluidos(df)
    return validos.groupby('produto',as_index=False)[['quantidade','receita']].sum().nlargest(10, 'quantidade')
# DataPilot

Painel de vendas em Python que também conversa: você pergunta em português e um agente de IA responde com as métricas calculadas pelo código.

A regra do projeto é: **o Python calcula, a IA só explica.** O agente foi feito sem framework, usando chamada de ferramentas pelo OpenRouter.

## Funcionalidades

**Painel**
- Receita total, número de pedidos e ticket médio
- Receita por mês, por cidade e por canal de venda
- Produtos mais vendidos, em gráfico e tabela
- Filtro por categoria

**Converse com os dados**
- Perguntas em linguagem natural sobre os indicadores
- O modelo escolhe qual função chamar para responder
- O chat considera a base completa, sem o filtro do painel

## Telas

![Painel de vendas](prints/painel.png)

![Painel de vendas](prints/painel2.png)

![Conversa com os dados](prints/chat.png)

## Dados

Os dados vêm de `data/sales.csv`, uma planilha de vendas de uma loja usada como base do desafio. Cada linha traz pedido, data, produto, categoria, cliente, cidade, canal, quantidade, preço unitário e status.

O script `preprocess.py` converte as datas, padroniza `status` e `canal`, remove linhas duplicadas, cria as colunas `mes` e `receita` e salva o resultado em `data_processed/sales_clean.csv` (separador `;` e decimal `,`).

As métricas de receita e vendas consideram apenas pedidos concluídos. A taxa de cancelamento considera todos os pedidos.

## Ferramentas do agente

| Ferramenta | O que retorna |
|---|---|
| `resumo_de_vendas` | Receita total, pedidos, pedidos concluídos, unidades vendidas, clientes únicos e ticket médio |
| `receita_mensal` | Receita por mês |
| `taxa_cancelamento` | Percentual de pedidos cancelados |
| `receita_cidades` | Receita por cidade |
| `receita_canal` | Receita por canal de venda |
| `top_produtos` | Os 10 produtos mais vendidos, com quantidade e receita |

## Melhorias em relação ao projeto base

- Gráfico e ferramenta de **receita por cidade**
- Gráfico e ferramenta de **receita por canal**
- Gráfico, tabela e ferramenta de **produtos mais vendidos**

## Como rodar

Requisito: Python 3.10 ou superior e uma chave do [OpenRouter](https://openrouter.ai).

1. Clone o repositório e entre na pasta:

```bash
git clone https://github.com/SEU-USUARIO/data-pilot.git
cd data-pilot
```

2. Crie o ambiente virtual e instale as dependências:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

3. Copie `.env.example` para `.env` e preencha:

```
OPENROUTER_API_KEY=sua-chave
OPENROUTER_MODEL=openrouter/free
```

4. Gere os dados tratados:

```bash
cd src
python preprocess.py
cd ..
```

5. Inicie o app:

```bash
streamlit run main.py
```

O modelo gratuito tem limite de uso e varia de velocidade, então uma resposta pode falhar. Nesse caso, tente novamente. Se trocar de modelo, confirme que ele suporta chamada de ferramentas.

## Estrutura

```
data-pilot/
├── data/sales.csv
├── data_processed/sales_clean.csv
├── docs/
│   ├── painel.png
│   └── chat.png
├── src/
│   ├── app.py
│   ├── llm.py
│   ├── metricas.py
│   └── preprocess.py
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

## Tecnologias

Python, pandas, Streamlit, Plotly e OpenRouter.

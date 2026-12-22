import json
from typing import cast
import os
from decimal import Decimal
import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter
from openrouter.components import (
    ChatFunctionToolFunctionTypedDict,
    ChatMessagesTypedDict
)

from src.metricas import *

DEFAULT_MODEL = "~openai/gpt-mini-latest"
MAX_TOOL_ROUNDS = 6

TOOLS: list[ChatFunctionToolFunctionTypedDict] = [
    {"type": "function",
     "function": {
         "name": "resumo_de_vendas",
         "description": "Retorna os principais indicadores consolidados das vendas.",
         "parameters": {"type": "object", "properties": {}}
     }
     },
    {"type": "function",
     "function": {
        "name": "receita_mensal",
        "description": "Retorna a receita de pedidos concluidos agrupada por mês.",
        "parameters": {"type": "object", "properties": {}}
          }
          },
    {"type": "function",
     "function": {
        "name": "taxa_cancelamento",
        "description": "Retorna a taxa de cancelamento dos pedidos, em percentual.",
        "parameters": {"type": "object", "properties": {}}
         }
         },
    {"type": "function",
     "function": {
        "name": "receita_cidades",
        "description": "Retorna a receita de pedidos concluidos agrupados por cidade.",
        "parameters": {"type": "object", "properties": {}}
        }
        },
    {"type": "function",
     "function": {
        "name": "receita_canal",
        "description": "Retorna a receita de pedidos concluidos agrupados por canal de vendas.",
        "parameters": {"type": "object", "properties": {}}
        }
        },
    {"type": "function",
     "function": {
        "name": "top_produtos",
        "description": "Retorna os produtos mais vendidos e a receita deles.",
        "parameters": {"type": "object", "properties": {}}
        }
        },
]


def execute_tool(name, df):
    tools: dict ={
        "resumo_de_vendas" : lambda: {
             "pedidos_concluidos" : len(pedidos_concluidos(df)),
             "receita_total": float(receita_total(df)),
             "total_pedidos" : total_pedidos(df),
             "produtos_vendidos" : produtos_vendidos(df),
             "clientes_unicos" : clientes_unicos(df),
             "valor_ticket_medio" : float(ticket_medio(df)),
        },
        "receita_mensal": lambda: {
            "receita_mensal":receita_mensal(df).to_dict(orient = "records")
        },
        "taxa_cancelamento": lambda: {"taxa_cancelamento": taxa_cancelamento(df)},
        "receita_cidades": lambda: {
            "receita_cidades":receita_cidades(df).to_dict(orient = "records")
                },
        "receita_canal": lambda: {
            "receita_canal":receita_canal(df).to_dict(orient = "records")
        },
        "top_produtos": lambda: {
            "top_produtos":top_produtos(df).to_dict(orient = "records")
        },

    }
    tool = tools.get(name)

    return tool() if tool else {"error" : f"Ferramenta desconhecida: {name}"}

def run_agent(client, question, df):
    messages: list[ChatMessagesTypedDict] = [
        {
            "role" : "system",
            "content": (
            "Você é um agente de análise de vendas. Responda em português do Brasil,"
            "Sem inventar dados. Use as ferramentas quando precisar de dados; elas são"
            "a única fote permitida.")
        },
        {"role": "user", "content": question}
    ]

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.send(
            model = os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
            messages = messages,
            tools = TOOLS,
            tool_choice = "auto"
        )
        message = response.choices[0].message
        tool_calls = message.tool_calls or []
        if not tool_calls:
            return(
                message.content
                if isinstance(message.content, str)
                else "O modelo não retornou uma resposta válida"
            )

        messages.append(
            cast(
                ChatMessagesTypedDict,
                cast(object, message.model_dump(exclude_none = True))
            )
        )

        for tool_call in tool_calls:
            try:
                json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                result = {"error": "Argumentos inválidos para a ferramenta."}
            else:
                result = execute_tool(tool_call.function.name, df)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content" : json.dumps(
                        result, ensure_ascii=False, default= _json_default
                    )
                }
            )
    return "Não foi possivel concluir a análise no número permitido de consultas."


def ask_openrouter(question, df):
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return "Sem api key"

    try:
        with OpenRouter(api_key=api_key) as client:
            return run_agent(client, question, df)
        if isinstance(content, str):
            return content
        return "O modelo não retornou uma resposta válida. Tente novamente."
    except Exception as exc:
        print(exc)
        return "Não foi possível conectar ao OpenRouter. Tente novamente"

def _json_default(value):
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Unsupported value: {type(value).__name__}")
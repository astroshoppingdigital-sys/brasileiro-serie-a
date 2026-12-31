from __future__ import annotations

import asyncio
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

TZ_BRT = ZoneInfo("America/Sao_Paulo")

ESPN_BASE_URL = (
    os.getenv("ESPN_API_BASE_URL")
    or "https://site.api.espn.com/apis/site/v2/sports/soccer"
).rstrip("/")

ESPN_BRASILEIRAO_LEAGUES: List[str] = [
    s.strip()
    for s in (os.getenv("ESPN_BRASILEIRAO_LEAGUES") or "bra.1").split(",")
    if s.strip()
]

ESCUDOS_CLUBES: Dict[str, str] = {
    "novorizontino": "https://i.postimg.cc/Z53XC0bt/images-removebg-preview.png",
    "novo horizontino": "https://i.postimg.cc/Z53XC0bt/images-removebg-preview.png",
    "grêmio novorizontino": "https://i.postimg.cc/Z53XC0bt/images-removebg-preview.png",
    "vila nova": "https://i.postimg.cc/wBg4MV4t/db07ea497d7012235c90871e9450759e.png",
    "vila nova fc": "https://i.postimg.cc/wBg4MV4t/db07ea497d7012235c90871e9450759e.png",
    "fortaleza": "https://i.postimg.cc/P5xkJdCQ/fortaleza-esporte-clube-logo-png-seeklogo-281975.png",
    "fortaleza ec": "https://i.postimg.cc/P5xkJdCQ/fortaleza-esporte-clube-logo-png-seeklogo-281975.png",
}

ESTADIOS_MANDANTES: Dict[str, str] = {
    "fluminense": "Maracanã, Rio de Janeiro - RJ",
    "red bull bragantino": "Estádio Nabi Abi Chedid, Bragança Paulista - SP",
    "bragantino": "Estádio Nabi Abi Chedid, Bragança Paulista - SP",
    "corinthians": "Neo Química Arena, São Paulo - SP",
    "são paulo": "Morumbi, São Paulo - SP",
    "mirassol": "Estádio José Maria de Campos Maia, Mirassol - SP",
    "atlético-mg": "Arena MRV, Belo Horizonte - MG",
    "grêmio": "Arena do Grêmio, Porto Alegre - RS",
    "coritiba": "Estádio Couto Pereira, Curitiba - PR",
    "vitória": "Barradão, Salvador - BA",
    "fortaleza": "Arena Castelão, Fortaleza - CE",
    "flamengo": "Maracanã, Rio de Janeiro - RJ",
    "vasco": "São Januário, Rio de Janeiro - RJ",
    "vasco da gama": "São Januário, Rio de Janeiro - RJ",
    "palmeiras": "Allianz Parque, São Paulo - SP",
    "santos": "Vila Belmiro, Santos - SP",
    "novorizontino": "Estádio Jorge Ismael de Biasi, Novo Horizonte - SP",
    "cruzeiro": "Mineirão, Belo Horizonte - MG",
    "juventude": "Estádio Alfredo Jaconi, Caxias do Sul - RS",
    "athletico-pr": "Ligga Arena, Curitiba - PR",
    "athletico paranaense": "Ligga Arena, Curitiba - PR",
    "bahia": "Casa de Apostas Arena Fonte Nova, Salvador - BA",
    "vila nova": "Estádio Serra Dourada, Goiânia - GO",
    "vila nova fc": "Estádio Serra Dourada, Goiânia - GO",
}

JANELAS_RODADAS_2027: Dict[int, str] = {
    1: "27 e 28 de janeiro de 2027",
    2: "3 e 4 de fevereiro de 2027",
    3: "10 e 11 de fevereiro de 2027",
    4: "17 e 18 de fevereiro de 2027",
    5: "10 e 11 de março de 2027",
    6: "13, 14 e 15 de março de 2027",
    7: "20 e 21 de março de 2027",
    8: "Aguardando data",
    9: "3, 4 e 5 de abril de 2027",
    10: "10, 11 e 12 de abril de 2027",
    11: "Aguardando data",
    12: "24, 25 ou 26 de abril de 2027",
    13: "1, 2 ou 3 de maio de 2027",
    14: "8, 9 ou 10 de maio de 2027",
    15: "15, 16 ou 17 de maio de 2027",
    16: "22, 23 ou 24 de maio de 2027",
    17: "29, 30 ou 31 de maio de 2027",
    18: "5 ou 6 de junho de 2027",
    19: "Aguardando data",
    20: "Aguardando data",
    21: "Aguardando data",
    22: "Aguardando data",
    23: "Aguardando data",
    24: "Aguardando data",
    25: "Aguardando data",
    26: "Aguardando data",
    27: "Aguardando data",
    28: "Aguardando data",
    29: "Aguardando data",
    30: "6 ou 7 de outubro de 2027",
    31: "9 a 11 de outubro de 2027",
    32: "16 a 18 de outubro de 2027",
    33: "23 a 25 de outubro de 2027",
    34: "27 e 28 de outubro de 2027",
    35: "3 e 4 de novembro de 2027",
    36: "20 a 22 de novembro de 2027",
    37: "27 e 28 de novembro de 2027",
    38: "1º de dezembro de 2027",
}

RODADAS_BRASILEIRAO_2027: Dict[int, List[Tuple[str, str]]] = {
    1: [
        ("Fluminense", "Mirassol"),
        ("Vasco", "Corinthians"),
        ("Palmeiras", "Fortaleza"),
        ("São Paulo", "Bahia"),
        ("Novorizontino", "Coritiba"),
        ("Atlético-MG", "Juventude"),
        ("Grêmio", "Red Bull Bragantino"),
        ("Athletico-PR", "Santos"),
        ("Vitória", "Cruzeiro"),
        ("Vila Nova", "Flamengo"),
    ],
    2: [
        ("Flamengo", "Athletico-PR"),
        ("Red Bull Bragantino", "Vitória"),
        ("Corinthians", "Fluminense"),
        ("Santos", "Atlético-MG"),
        ("Mirassol", "Grêmio"),
        ("Cruzeiro", "Palmeiras"),
        ("Juventude", "São Paulo"),
        ("Coritiba", "Vasco"),
        ("Bahia", "Novorizontino"),
        ("Fortaleza", "Vila Nova"),
    ],
    3: [
        ("Fluminense", "Bahia"),
        ("Red Bull Bragantino", "Mirassol"),
        ("Palmeiras", "Vasco"),
        ("São Paulo", "Cruzeiro"),
        ("Novorizontino", "Santos"),
        ("Atlético-MG", "Corinthians"),
        ("Grêmio", "Flamengo"),
        ("Athletico-PR", "Juventude"),
        ("Vitória", "Vila Nova"),
        ("Fortaleza", "Coritiba"),
    ],
    4: [
        ("Flamengo", "Fortaleza"),
        ("Vasco", "Novorizontino"),
        ("Corinthians", "Red Bull Bragantino"),
        ("Santos", "Vitória"),
        ("Mirassol", "São Paulo"),
        ("Cruzeiro", "Fluminense"),
        ("Juventude", "Palmeiras"),
        ("Coritiba", "Grêmio"),
        ("Bahia", "Atlético-MG"),
        ("Vila Nova", "Athletico-PR"),
    ],
    5: [
        ("Fluminense", "Grêmio"),
        ("Vasco", "Flamengo"),
        ("Palmeiras", "Mirassol"),
        ("São Paulo", "Corinthians"),
        ("Novorizontino", "Red Bull Bragantino"),
        ("Atlético-MG", "Cruzeiro"),
        ("Juventude", "Vila Nova"),
        ("Athletico-PR", "Coritiba"),
        ("Bahia", "Vitória"),
        ("Fortaleza", "Santos"),
    ],
    6: [
        ("Flamengo", "Juventude"),
        ("Red Bull Bragantino", "Coritiba"),
        ("Corinthians", "Novorizontino"),
        ("Santos", "Palmeiras"),
        ("Mirassol", "Fortaleza"),
        ("Cruzeiro", "Bahia"),
        ("Grêmio", "Atlético-MG"),
        ("Athletico-PR", "Fluminense"),
        ("Vitória", "São Paulo"),
        ("Vila Nova", "Vasco"),
    ],
    7: [
        ("Fluminense", "Vila Nova"),
        ("Vasco", "Athletico-PR"),
        ("Palmeiras", "Flamengo"),
        ("São Paulo", "Grêmio"),
        ("Novorizontino", "Vitória"),
        ("Atlético-MG", "Red Bull Bragantino"),
        ("Juventude", "Cruzeiro"),
        ("Coritiba", "Mirassol"),
        ("Bahia", "Santos"),
        ("Fortaleza", "Corinthians"),
    ],
    8: [
        ("Fluminense", "Atlético-MG"),
        ("Red Bull Bragantino", "São Paulo"),
        ("Corinthians", "Coritiba"),
        ("Santos", "Flamengo"),
        ("Mirassol", "Bahia"),
        ("Cruzeiro", "Vasco da Gama"),
        ("Grêmio", "Fortaleza"),
        ("Athletico-PR", "Novorizontino"),
        ("Vitória", "Juventude"),
        ("Vila Nova", "Palmeiras"),
    ],
    9: [
        ("Flamengo", "Cruzeiro"),
        ("Vasco", "Grêmio"),
        ("Palmeiras", "Athletico-PR"),
        ("Santos", "São Paulo"),
        ("Novorizontino", "Mirassol"),
        ("Atlético-MG", "Vitória"),
        ("Juventude", "Fluminense"),
        ("Coritiba", "Vila Nova"),
        ("Bahia", "Corinthians"),
        ("Fortaleza", "Red Bull Bragantino"),
    ],
    10: [
        ("Fluminense", "Flamengo"),
        ("Red Bull Bragantino", "Juventude"),
        ("Palmeiras", "Corinthians"),
        ("São Paulo", "Novorizontino"),
        ("Mirassol", "Cruzeiro"),
        ("Atlético-MG", "Coritiba"),
        ("Grêmio", "Santos"),
        ("Athletico-PR", "Fortaleza"),
        ("Vitória", "Vasco"),
        ("Vila Nova", "Bahia"),
    ],
    11: [
        ("Flamengo", "Vitória"),
        ("Vasco", "Atlético-MG"),
        ("Corinthians", "Vila Nova"),
        ("Santos", "Mirassol"),
        ("Novorizontino", "Palmeiras"),
        ("Cruzeiro", "Athletico-PR"),
        ("Juventude", "Grêmio"),
        ("Coritiba", "São Paulo"),
        ("Bahia", "Bragantino"),
        ("Fortaleza", "Fluminense"),
    ],
    12: [
        ("Fluminense", "Santos"),
        ("Red Bull Bragantino", "Cruzeiro"),
        ("Corinthians", "Juventude"),
        ("São Paulo", "Vasco"),
        ("Mirassol", "Flamengo"),
        ("Atlético-MG", "Vila Nova"),
        ("Grêmio", "Athletico-PR"),
        ("Coritiba", "Bahia"),
        ("Vitória", "Palmeiras"),
        ("Fortaleza", "Novorizontino"),
    ],
    13: [
        ("Flamengo", "Corinthians"),
        ("Vasco", "Red Bull Bragantino"),
        ("Palmeiras", "Atlético-MG"),
        ("Santos", "Coritiba"),
        ("Novorizontino", "Fluminense"),
        ("Cruzeiro", "Grêmio"),
        ("Juventude", "Mirassol"),
        ("Athletico-PR", "Vitória"),
        ("Bahia", "Fortaleza"),
        ("Vila Nova", "São Paulo"),
    ],
    14: [
        ("Fluminense", "Vasco"),
        ("Red Bull Bragantino", "Palmeiras"),
        ("Corinthians", "Santos"),
        ("São Paulo", "Athletico-PR"),
        ("Novorizontino", "Vila Nova"),
        ("Atlético-MG", "Mirassol"),
        ("Grêmio", "Vitória"),
        ("Coritiba", "Cruzeiro"),
        ("Bahia", "Flamengo"),
        ("Fortaleza", "Juventude"),
    ],
    15: [
        ("Flamengo", "Novorizontino"),
        ("Vasco", "Bahia"),
        ("Palmeiras", "São Paulo"),
        ("Santos", "Red Bull Bragantino"),
        ("Mirassol", "Corinthians"),
        ("Cruzeiro", "Fortaleza"),
        ("Juventude", "Coritiba"),
        ("Athletico-PR", "Atlético-MG"),
        ("Vitória", "Fluminense"),
        ("Vila Nova", "Grêmio"),
    ],
    16: [
        ("Fluminense", "Palmeiras"),
        ("Red Bull Bragantino", "Vila Nova"),
        ("Corinthians", "Cruzeiro"),
        ("Santos", "Juventude"),
        ("Mirassol", "Vasco"),
        ("Atlético-MG", "São Paulo"),
        ("Grêmio", "Novorizontino"),
        ("Coritiba", "Flamengo"),
        ("Bahia", "Athletico-PR"),
        ("Fortaleza", "Vitória"),
    ],
    17: [
        ("Flamengo", "Red Bull Bragantino"),
        ("Vasco", "Fortaleza"),
        ("Palmeiras", "Grêmio"),
        ("São Paulo", "Fluminense"),
        ("Novorizontino", "Atlético-MG"),
        ("Cruzeiro", "Santos"),
        ("Juventude", "Bahia"),
        ("Athletico-PR", "Corinthians"),
        ("Vitória", "Coritiba"),
        ("Vila Nova", "Mirassol"),
    ],
    18: [
        ("Flamengo", "São Paulo"),
        ("Red Bull Bragantino", "Fluminense"),
        ("Corinthians", "Vitória"),
        ("Santos", "Vila Nova"),
        ("Mirassol", "Athletico-PR"),
        ("Cruzeiro", "Novorizontino"),
        ("Juventude", "Vasco"),
        ("Coritiba", "Palmeiras"),
        ("Bahia", "Grêmio"),
        ("Fortaleza", "Atlético-MG"),
    ],
    19: [
        ("Fluminense", "Coritiba"),
        ("Vasco", "Santos"),
        ("Palmeiras", "Bahia"),
        ("São Paulo", "Fortaleza"),
        ("Novorizontino", "Juventude"),
        ("Atlético-MG", "Flamengo"),
        ("Grêmio", "Corinthians"),
        ("Athletico-PR", "Red Bull Bragantino"),
        ("Vitória", "Mirassol"),
        ("Vila Nova", "Cruzeiro"),
    ],
    20: [
        ("Flamengo", "Vila Nova"),
        ("Red Bull Bragantino", "Grêmio"),
        ("Corinthians", "Vasco"),
        ("Santos", "Athletico-PR"),
        ("Mirassol", "Fluminense"),
        ("Cruzeiro", "Vitória"),
        ("Juventude", "Atlético-MG"),
        ("Coritiba", "Novorizontino"),
        ("Bahia", "São Paulo"),
        ("Fortaleza", "Palmeiras"),
    ],
    21: [
        ("Fluminense", "Corinthians"),
        ("Vasco", "Coritiba"),
        ("Palmeiras", "Cruzeiro"),
        ("São Paulo", "Juventude"),
        ("Novorizontino", "Bahia"),
        ("Atlético-MG", "Santos"),
        ("Grêmio", "Mirassol"),
        ("Athletico-PR", "Flamengo"),
        ("Vitória", "Red Bull Bragantino"),
        ("Vila Nova", "Fortaleza"),
    ],
    22: [
        ("Flamengo", "Grêmio"),
        ("Vasco", "Palmeiras"),
        ("Corinthians", "Atlético-MG"),
        ("Santos", "Novorizontino"),
        ("Mirassol", "Red Bull Bragantino"),
        ("Cruzeiro", "São Paulo"),
        ("Juventude", "Athletico-PR"),
        ("Coritiba", "Fortaleza"),
        ("Bahia", "Fluminense"),
        ("Vila Nova", "Vitória"),
    ],
    23: [
        ("Fluminense", "Cruzeiro"),
        ("Red Bull Bragantino", "Corinthians"),
        ("Palmeiras", "Juventude"),
        ("São Paulo", "Mirassol"),
        ("Novorizontino", "Vasco"),
        ("Atlético-MG", "Bahia"),
        ("Grêmio", "Coritiba"),
        ("Athletico-PR", "Vila Nova"),
        ("Vitória", "Santos"),
        ("Fortaleza", "Flamengo"),
    ],
    24: [
        ("Flamengo", "Vasco"),
        ("Red Bull Bragantino", "Novorizontino"),
        ("Corinthians", "São Paulo"),
        ("Santos", "Fortaleza"),
        ("Mirassol", "Palmeiras"),
        ("Cruzeiro", "Atlético-MG"),
        ("Grêmio", "Fluminense"),
        ("Coritiba", "Athletico-PR"),
        ("Vitória", "Bahia"),
        ("Vila Nova", "Juventude"),
    ],
    25: [
        ("Fluminense", "Athletico-PR"),
        ("Vasco", "Vila Nova"),
        ("Palmeiras", "Santos"),
        ("São Paulo", "Vitória"),
        ("Novorizontino", "Corinthians"),
        ("Atlético-MG", "Grêmio"),
        ("Juventude", "Flamengo"),
        ("Coritiba", "Red Bull Bragantino"),
        ("Bahia", "Cruzeiro"),
        ("Fortaleza", "Mirassol"),
    ],
    26: [
        ("Flamengo", "Palmeiras"),
        ("Red Bull Bragantino", "Atlético-MG"),
        ("Corinthians", "Fortaleza"),
        ("Santos", "Bahia"),
        ("Mirassol", "Coritiba"),
        ("Cruzeiro", "Juventude"),
        ("Grêmio", "São Paulo"),
        ("Athletico-PR", "Vasco"),
        ("Vitória", "Novorizontino"),
        ("Vila Nova", "Fluminense"),
    ],
    27: [
        ("Flamengo", "Santos"),
        ("Vasco", "Cruzeiro"),
        ("Palmeiras", "Vila Nova"),
        ("São Paulo", "Red Bull Bragantino"),
        ("Novorizontino", "Athletico-PR"),
        ("Atlético-MG", "Fluminense"),
        ("Juventude", "Vitória"),
        ("Coritiba", "Corinthians"),
        ("Bahia", "Mirassol"),
        ("Fortaleza", "Grêmio"),
    ],
    28: [
        ("Fluminense", "Juventude"),
        ("Red Bull Bragantino", "Fortaleza"),
        ("Corinthians", "Bahia"),
        ("São Paulo", "Santos"),
        ("Mirassol", "Novorizontino"),
        ("Cruzeiro", "Flamengo"),
        ("Grêmio", "Vasco"),
        ("Athletico-PR", "Palmeiras"),
        ("Vitória", "Atlético-MG"),
        ("Vila Nova", "Coritiba"),
    ],
    29: [
        ("Flamengo", "Fluminense"),
        ("Vasco", "Vitória"),
        ("Corinthians", "Palmeiras"),
        ("Santos", "Grêmio"),
        ("Novorizontino", "São Paulo"),
        ("Cruzeiro", "Mirassol"),
        ("Juventude", "Red Bull Bragantino"),
        ("Coritiba", "Atlético-MG"),
        ("Bahia", "Vila Nova"),
        ("Fortaleza", "Athletico-PR"),
    ],
    30: [
        ("Fluminense", "Fortaleza"),
        ("Red Bull Bragantino", "Bahia"),
        ("Palmeiras", "Novorizontino"),
        ("São Paulo", "Coritiba"),
        ("Mirassol", "Santos"),
        ("Atlético-MG", "Vasco"),
        ("Grêmio", "Juventude"),
        ("Athletico-PR", "Cruzeiro"),
        ("Vitória", "Flamengo"),
        ("Vila Nova", "Corinthians"),
    ],
    31: [
        ("Flamengo", "Mirassol"),
        ("Vasco", "São Paulo"),
        ("Palmeiras", "Vitória"),
        ("Santos", "Fluminense"),
        ("Novorizontino", "Fortaleza"),
        ("Cruzeiro", "Red Bull Bragantino"),
        ("Juventude", "Corinthians"),
        ("Athletico-PR", "Grêmio"),
        ("Bahia", "Coritiba"),
        ("Vila Nova", "Atlético-MG"),
    ],
    32: [
        ("Fluminense", "Novorizontino"),
        ("Red Bull Bragantino", "Vasco"),
        ("Corinthians", "Flamengo"),
        ("São Paulo", "Vila Nova"),
        ("Mirassol", "Juventude"),
        ("Atlético-MG", "Palmeiras"),
        ("Grêmio", "Cruzeiro"),
        ("Coritiba", "Santos"),
        ("Vitória", "Athletico-PR"),
        ("Fortaleza", "Bahia"),
    ],
    33: [
        ("Flamengo", "Bahia"),
        ("Vasco", "Fluminense"),
        ("Palmeiras", "Red Bull Bragantino"),
        ("Santos", "Corinthians"),
        ("Mirassol", "Atlético-MG"),
        ("Cruzeiro", "Coritiba"),
        ("Juventude", "Fortaleza"),
        ("Athletico-PR", "São Paulo"),
        ("Vitória", "Grêmio"),
        ("Vila Nova", "Novorizontino"),
    ],
    34: [
        ("Fluminense", "Vitória"),
        ("Red Bull Bragantino", "Santos"),
        ("Corinthians", "Mirassol"),
        ("São Paulo", "Palmeiras"),
        ("Novorizontino", "Flamengo"),
        ("Atlético-MG", "Athletico-PR"),
        ("Grêmio", "Vila Nova"),
        ("Coritiba", "Juventude"),
        ("Bahia", "Vasco"),
        ("Fortaleza", "Cruzeiro"),
    ],
    35: [
        ("Flamengo", "Coritiba"),
        ("Vasco", "Mirassol"),
        ("Palmeiras", "Fluminense"),
        ("São Paulo", "Atlético-MG"),
        ("Novorizontino", "Grêmio"),
        ("Cruzeiro", "Corinthians"),
        ("Juventude", "Santos"),
        ("Athletico-PR", "Bahia"),
        ("Vitória", "Fortaleza"),
        ("Vila Nova", "Red Bull Bragantino"),
    ],
    36: [
        ("Fluminense", "São Paulo"),
        ("Red Bull Bragantino", "Flamengo"),
        ("Corinthians", "Athletico-PR"),
        ("Santos", "Cruzeiro"),
        ("Mirassol", "Vila Nova"),
        ("Atlético-MG", "Novorizontino"),
        ("Grêmio", "Palmeiras"),
        ("Coritiba", "Vitória"),
        ("Bahia", "Juventude"),
        ("Fortaleza", "Vasco"),
    ],
    37: [
        ("Fluminense", "Red Bull Bragantino"),
        ("Vasco", "Juventude"),
        ("Palmeiras", "Coritiba"),
        ("São Paulo", "Flamengo"),
        ("Novorizontino", "Cruzeiro"),
        ("Atlético-MG", "Fortaleza"),
        ("Grêmio", "Bahia"),
        ("Athletico-PR", "Mirassol"),
        ("Vitória", "Corinthians"),
        ("Vila Nova", "Santos"),
    ],
    38: [
        ("Flamengo", "Atlético-MG"),
        ("Red Bull Bragantino", "Athletico-PR"),
        ("Corinthians", "Grêmio"),
        ("Santos", "Vasco"),
        ("Mirassol", "Vitória"),
        ("Cruzeiro", "Vila Nova"),
        ("Juventude", "Novorizontino"),
        ("Coritiba", "Fluminense"),
        ("Bahia", "Palmeiras"),
        ("Fortaleza", "São Paulo"),
    ],
}


def _normalizar_clube(nome: Optional[str]) -> str:
    return (nome or "").strip().lower()


def _obter_escudo(nome: Optional[str], fallback_espn: Optional[str] = None) -> Optional[str]:
    chave = _normalizar_clube(nome)
    if chave in ESCUDOS_CLUBES and ESCUDOS_CLUBES[chave]:
        return ESCUDOS_CLUBES[chave]
    return fallback_espn


def _obter_estadio_mandante(mandante: Optional[str], fallback: Optional[str] = None) -> Optional[str]:
    chave = _normalizar_clube(mandante)
    if chave in ESTADIOS_MANDANTES:
        return ESTADIOS_MANDANTES[chave]
    return fallback


def construir_jogos_acumulados(
    rodadas: Optional[Dict[int, List[Tuple[str, str]]]] = None,
) -> List[Dict[str, Any]]:
    mapa = rodadas or RODADAS_BRASILEIRAO_2027
    jogos: List[Dict[str, Any]] = []
    for num_rodada in sorted(mapa.keys()):
        janela = JANELAS_RODADAS_2027.get(num_rodada, "Aguardando data")
        for idx, (mandante, visitante) in enumerate(mapa[num_rodada]):
            escudo_m = _obter_escudo(mandante)
            escudo_v = _obter_escudo(visitante)
            jogos.append(
                {
                    "id": f"brasileirao-2027-r{num_rodada}-{idx + 1}",
                    "name": f"{mandante} vs {visitante}",
                    "competicao": "Campeonato Brasileiro Série A",
                    "fase": "Pontos Corridos",
                    "status_fase": "aguardando_data",
                    "rodada": f"{num_rodada}ª Rodada",
                    "rodada_numero": num_rodada,
                    "janela_rodada": janela,
                    "permite_prorrogacao": False,
                    "permite_penaltis": False,
                    "data_hora": None,
                    "data_texto": "Aguardando data",
                    "estadio": _obter_estadio_mandante(mandante, ""),
                    "mandante": mandante,
                    "visitante": visitante,
                    "escudo_mandante": escudo_m,
                    "escudo_visitante": escudo_v,
                    "home_logo": escudo_m,
                    "away_logo": escudo_v,
                    "placar_mandante": None,
                    "placar_visitante": None,
                    "placar": "vs",
                    "minuto": None,
                    "periodo": None,
                    "status": "agendado",
                    "encerrado": False,
                    "teve_prorrogacao": False,
                    "foi_para_penaltis": False,
                    "gols": [],
                    "cartoes_amarelos": [],
                    "cartoes_vermelhos": [],
                    "penaltis": None,
                }
            )
    return jogos


JOGOS_BRASILEIRAO_2027_ACUMULADOS: List[Dict[str, Any]] = construir_jogos_acumulados()

STATUS_ENCERRADOS_FONTE = {
    "encerrado",
    "finalizado",
    "ft",
    "status_final",
    "status_full_time",
}


def _parse_iso_brt(valor: Optional[str]) -> Optional[datetime]:
    if not valor:
        return None
    texto = valor.replace("Z", "+00:00")
    dt = datetime.fromisoformat(texto)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=TZ_BRT)
    return dt.astimezone(TZ_BRT)


def _extrair_minuto_base(minuto: Any) -> Tuple[Optional[int], bool, str]:
    if minuto is None:
        return (None, False, "")
    texto = str(minuto).strip()
    if not texto:
        return (None, False, "")
    tem_acrescimo = "+" in texto
    base_str = texto.split("+")[0].replace("'", "").strip()
    try:
        return (int(base_str), tem_acrescimo, texto)
    except ValueError:
        return (None, tem_acrescimo, texto)


def _classificar_por_minuto_e_periodo(
    minuto: Any,
    periodo: Optional[str],
    status_raw: str,
) -> Tuple[str, str, str]:
    p = (periodo or status_raw or "").strip().lower()
    min_num, tem_acrescimo, _ = _extrair_minuto_base(minuto)

    if p in {"intervalo", "ht", "status_halftime"}:
        return ("ao_vivo", "Intervalo em descanso", "#EAB308")
    if p in {"1t", "primeiro_tempo", "1h"}:
        rotulo = "Acréscimos 1ºT" if (tem_acrescimo or (min_num is not None and min_num > 45)) else "1º Tempo"
        return ("ao_vivo", rotulo, "#16A34A")
    if p in {"2t", "segundo_tempo", "2h"}:
        rotulo = "Acréscimos 2ºT" if (tem_acrescimo or (min_num is not None and min_num > 90)) else "2º Tempo"
        return ("ao_vivo", rotulo, "#16A34A")
    if min_num is not None:
        if min_num <= 45:
            return ("ao_vivo", "Acréscimos 1ºT" if tem_acrescimo else "1º Tempo", "#16A34A")
        return ("ao_vivo", "Acréscimos 2ºT" if tem_acrescimo else "2º Tempo", "#16A34A")
    if p in {"acrescimos", "stoppage"}:
        return ("ao_vivo", "Nos acréscimos", "#16A34A")
    return ("ao_vivo", "Em andamento", "#16A34A")


def _normalizar_gol(gol: Dict[str, Any], mandante: str, visitante: str) -> Dict[str, Any]:
    jogador = gol.get("jogador") or gol.get("autor") or gol.get("player") or gol.get("scorer") or ""
    time_raw = gol.get("time") or gol.get("clube") or gol.get("team") or ""
    lado = gol.get("lado")
    if not lado and time_raw:
        t_norm = _normalizar_clube(time_raw)
        if t_norm == _normalizar_clube(mandante):
            lado = "mandante"
        elif t_norm == _normalizar_clube(visitante):
            lado = "visitante"
    minuto_raw = gol.get("minuto") or gol.get("minute")
    min_num, tem_acrescimo, _ = _extrair_minuto_base(minuto_raw)
    return {
        "jogador": jogador,
        "autor": jogador,
        "time": time_raw,
        "lado": lado,
        "minuto": minuto_raw,
        "minuto_base": min_num,
        "acrescimo": tem_acrescimo,
        "periodo": "tempo_normal",
        "tipo": gol.get("tipo") or ("contra" if gol.get("gol_contra") else "normal"),
    }


def _normalizar_cartao(cartao: Dict[str, Any], cor: str) -> Dict[str, Any]:
    jogador = cartao.get("jogador") or cartao.get("autor") or cartao.get("player") or ""
    return {
        "jogador": jogador,
        "time": cartao.get("time") or cartao.get("clube") or cartao.get("team") or "",
        "minuto": cartao.get("minuto") or cartao.get("minute"),
        "cor": cor,
    }


class SportsService:
    POLLING_SEGUNDOS = 30
    _cache_jogos: List[Dict[str, Any]] = []
    _polling_task: Optional[asyncio.Task] = None

    @classmethod
    def _buscar_espn(cls) -> List[Dict[str, Any]]:
        jogos_base = construir_jogos_acumulados()
        por_chave: Dict[Tuple[str, str], Dict[str, Any]] = {
            (_normalizar_clube(j["mandante"]), _normalizar_clube(j["visitante"])): j
            for j in jogos_base
        }
        for league in ESPN_BRASILEIRAO_LEAGUES:
            url = f"{ESPN_BASE_URL}/{league}/scoreboard"
            req = urllib.request.Request(
                url,
                headers={"Accept": "application/json", "User-Agent": "BrasileiraoAPI/1.0"},
            )
            try:
                with urllib.request.urlopen(req, timeout=8) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError):
                continue

            for ev in payload.get("events") or []:
                titulo = (ev.get("name") or "").lower()
                for (m_norm, v_norm), base in por_chave.items():
                    if m_norm in titulo and v_norm in titulo:
                        competitions = ev.get("competitions") or []
                        comp = competitions[0] if competitions else {}
                        competitors = comp.get("competitors") or []
                        home = next((c for c in competitors if c.get("homeAway") == "home"), {})
                        away = next((c for c in competitors if c.get("homeAway") == "away"), {})
                        status_type = ((comp.get("status") or ev.get("status") or {}).get("type") or {})
                        if status_type.get("completed"):
                            base["status"] = "encerrado"
                            base["encerrado"] = True
                        elif (status_type.get("state") or "").lower() == "in":
                            base["status"] = "ao_vivo"
                        if str(home.get("score", "")).isdigit():
                            base["placar_mandante"] = int(home["score"])
                        if str(away.get("score", "")).isdigit():
                            base["placar_visitante"] = int(away["score"])
                        if ev.get("date"):
                            base["data_hora"] = ev["date"]
                            dt_brt = _parse_iso_brt(ev["date"])
                            if dt_brt:
                                base["data_texto"] = dt_brt.strftime("%d/%m/%Y - %H:%M")
                        break
        return jogos_base

    @classmethod
    def buscar_fonte_externa(cls) -> List[Dict[str, Any]]:
        jogos_espn = cls._buscar_espn()
        if jogos_espn:
            return jogos_espn
        if cls._cache_jogos:
            return [dict(item) for item in cls._cache_jogos]
        return construir_jogos_acumulados()

    @classmethod
    def _obter_jogos_sincronos(cls) -> List[Dict[str, Any]]:
        if cls._cache_jogos:
            return [dict(item) for item in cls._cache_jogos]
        jogos = cls.buscar_fonte_externa()
        cls._cache_jogos = [dict(item) for item in jogos]
        return jogos

    @classmethod
    def enriquecer_jogo(cls, jogo: Dict[str, Any], agora: Optional[datetime] = None) -> Dict[str, Any]:
        now = (agora or datetime.now(TZ_BRT)).astimezone(TZ_BRT)
        item = dict(jogo)
        mandante = item.get("mandante") or ""
        visitante = item.get("visitante") or ""
        escudo_m = _obter_escudo(mandante, item.get("escudo_mandante") or item.get("home_logo"))
        escudo_v = _obter_escudo(visitante, item.get("escudo_visitante") or item.get("away_logo"))

        item["estadio"] = _obter_estadio_mandante(mandante, item.get("estadio"))
        item["escudo_mandante"] = escudo_m
        item["escudo_visitante"] = escudo_v
        item["home_logo"] = escudo_m
        item["away_logo"] = escudo_v

        if not item.get("data_hora"):
            item["data_texto"] = "Aguardando data"

        gols = [_normalizar_gol(g, mandante, visitante) for g in (item.get("gols") or []) if isinstance(g, dict)]
        amarelos = [_normalizar_cartao(c, "amarelo") for c in (item.get("cartoes_amarelos") or []) if isinstance(c, dict)]
        vermelhos = [_normalizar_cartao(c, "vermelho") for c in (item.get("cartoes_vermelhos") or []) if isinstance(c, dict)]

        status_raw = (item.get("status") or "agendado").strip().lower()
        encerrado_fonte = bool(item.get("encerrado")) or (status_raw in STATUS_ENCERRADOS_FONTE)
        inicio = _parse_iso_brt(item.get("data_hora"))

        if encerrado_fonte:
            status_final, tempo_jogo, cor_hex = "encerrado", item.get("tempo_jogo") or "Encerrado", "#64748B"
        elif status_raw in {"intervalo", "ht"}:
            status_final, tempo_jogo, cor_hex = "ao_vivo", "Intervalo em descanso", "#EAB308"
        elif status_raw in {"ao_vivo", "live", "em_andamento", "1t", "2t"} or item.get("minuto") is not None or (
            inicio is not None and now >= (inicio - timedelta(minutes=10))
        ):
            status_final, tempo_jogo, cor_hex = _classificar_por_minuto_e_periodo(
                item.get("minuto"), item.get("periodo"), status_raw
            )
        else:
            status_final, tempo_jogo, cor_hex = "agendado", "Agendado", "#38BDF8"

        placar_m = item.get("placar_mandante")
        placar_v = item.get("placar_visitante")
        placar_texto = (
            f"{placar_m} - {placar_v}"
            if (placar_m is not None and placar_v is not None)
            else (item.get("placar") or "vs")
        )
        vencedor = item.get("vencedor")
        if not vencedor and placar_m is not None and placar_v is not None and placar_m != placar_v:
            vencedor = "mandante" if placar_m > placar_v else "visitante"

        item.update(
            {
                "fonte": "espn",
                "status": status_final,
                "encerrado": status_final == "encerrado",
                "tempo_jogo": tempo_jogo,
                "cor_hex": cor_hex,
                "polling_segundos": cls.POLLING_SEGUNDOS,
                "placar": placar_texto,
                "vencedor": vencedor,
                "gols": gols,
                "total_gols": len(gols),
                "cartoes_amarelos": amarelos,
                "cartoes_vermelhos": vermelhos,
                "tem_cartoes": bool(amarelos or vermelhos),
                "permite_prorrogacao": False,
                "permite_penaltis": False,
                "teve_prorrogacao": False,
                "foi_para_penaltis": False,
                "em_prorrogacao": False,
                "em_penaltis": False,
                "penaltis": None,
            }
        )
        return item

    @classmethod
    def calcular_contador_rodadas(
        cls,
        jogos: List[Dict[str, Any]],
        agora: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        now = (agora or datetime.now(TZ_BRT)).astimezone(TZ_BRT)
        rodadas_iniciadas: List[int] = []

        for num_rodada in sorted(RODADAS_BRASILEIRAO_2027.keys()):
            partidas_rodada = [j for j in jogos if j.get("rodada_numero") == num_rodada]
            iniciou = False

            for j in partidas_rodada:
                if j.get("status") in {"ao_vivo", "encerrado"}:
                    iniciou = True
                    break
                inicio = _parse_iso_brt(j.get("data_hora"))
                if inicio is not None and now >= (inicio - timedelta(minutes=10)):
                    iniciou = True
                    break

            if iniciou:
                rodadas_iniciadas.append(num_rodada)

        rodada_atual = max(rodadas_iniciadas) if rodadas_iniciadas else 0
        return {
            "rodada_atual": rodada_atual,
            "total_rodadas": 38,
            "rodadas_iniciadas": rodadas_iniciadas,
            "em_andamento": rodada_atual > 0,
            "label": f"{rodada_atual}/38" if rodada_atual > 0 else "0/38",
        }

    @classmethod
    def obter_brasileirao_2027(
        cls,
        aba: Optional[str] = None,
        rodada: Optional[int] = None,
    ) -> Dict[str, Any]:
        jogos_todos = [cls.enriquecer_jogo(j) for j in cls._obter_jogos_sincronos()]
        contador_rodadas = cls.calcular_contador_rodadas(jogos_todos)
        rodada_atual = contador_rodadas["rodada_atual"]

        jogos = jogos_todos
        if rodada is not None:
            jogos = [j for j in jogos if j.get("rodada_numero") == rodada]

        aba_norm = (aba or "").strip().lower()
        filtrados = (
            [j for j in jogos if j["status"] == aba_norm]
            if aba_norm in {"agendado", "ao_vivo", "encerrado"}
            else jogos
        )

        return {
            "competicao": "Campeonato Brasileiro Série A",
            "slug": "brasileirao",
            "rodada_atual": rodada_atual,
            "rodada": f"{rodada}ª Rodada" if rodada is not None else "Aguardando data",
            "rodadas_disponiveis": sorted(RODADAS_BRASILEIRAO_2027.keys()),
            "contador_rodadas": contador_rodadas,
            "fonte": "espn",
            "aba": aba_norm or "todos",
            "polling_segundos": cls.POLLING_SEGUNDOS,
            "total": len(filtrados),
            "contadores": {
                "todos": len(jogos),
                "agendado": sum(1 for j in jogos if j["status"] == "agendado"),
                "ao_vivo": sum(1 for j in jogos if j["status"] == "ao_vivo"),
                "encerrado": sum(1 for j in jogos if j["status"] == "encerrado"),
            },
            "partidas": filtrados,
        }

    @classmethod
    def obter_tabela_brasileirao_2027(cls) -> Dict[str, Any]:
        forcar_zerada = (
            os.getenv("BRASILEIRAO_TABELA_ZERADA", "true")
        ).strip().lower() in {"1", "true", "sim", "yes"}

        jogos_todos = [cls.enriquecer_jogo(j) for j in cls._obter_jogos_sincronos()]
        contador_rodadas = cls.calcular_contador_rodadas(jogos_todos)

        clubes_set = set()
        for confrontos in RODADAS_BRASILEIRAO_2027.values():
            for mandante, visitante in confrontos:
                clubes_set.add(mandante)
                clubes_set.add(visitante)

        stats: Dict[str, Dict[str, Any]] = {
            clube: {
                "clube": clube,
                "escudo": _obter_escudo(clube),
                "pontos": 0,
                "jogos": 0,
                "vitorias": 0,
                "empates": 0,
                "derrotas": 0,
                "gols_pro": 0,
                "gols_contra": 0,
                "saldo_gols": 0,
            }
            for clube in clubes_set
        }

        if not forcar_zerada:
            for jogo in jogos_todos:
                if not jogo.get("encerrado"):
                    continue
                gm = jogo.get("placar_mandante")
                gv = jogo.get("placar_visitante")
                if gm is None or gv is None:
                    continue

                m = jogo["mandante"]
                v = jogo["visitante"]
                if m not in stats or v not in stats:
                    continue

                stats[m]["jogos"] += 1
                stats[v]["jogos"] += 1
                stats[m]["gols_pro"] += gm
                stats[m]["gols_contra"] += gv
                stats[v]["gols_pro"] += gv
                stats[v]["gols_contra"] += gm

                if gm > gv:
                    stats[m]["vitorias"] += 1
                    stats[m]["pontos"] += 3
                    stats[v]["derrotas"] += 1
                elif gv > gm:
                    stats[v]["vitorias"] += 1
                    stats[v]["pontos"] += 3
                    stats[m]["derrotas"] += 1
                else:
                    stats[m]["empates"] += 1
                    stats[v]["empates"] += 1
                    stats[m]["pontos"] += 1
                    stats[v]["pontos"] += 1

        for item in stats.values():
            item["saldo_gols"] = item["gols_pro"] - item["gols_contra"]

        ordenada = sorted(
            stats.values(),
            key=lambda c: (
                -c["pontos"],
                -c["vitorias"],
                -c["saldo_gols"],
                -c["gols_pro"],
                c["clube"],
            ),
        )

        tabela = [
            {"posicao": idx + 1, **clube_stats}
            for idx, clube_stats in enumerate(ordenada)
        ]

        rodada_num = 0 if forcar_zerada else contador_rodadas["rodada_atual"]
        contador_final = (
            {
                "rodada_atual": 0,
                "total_rodadas": 38,
                "rodadas_iniciadas": [],
                "em_andamento": False,
                "label": "0/38",
            }
            if forcar_zerada
            else contador_rodadas
        )

        return {
            "competicao": "Campeonato Brasileiro Série A",
            "slug": "brasileirao",
            "rodada_numero": rodada_num,
            "rodada": f"{rodada_num}ª Rodada" if rodada_num > 0 else "Aguardando data",
            "contador_rodadas": contador_final,
            "fonte": "espn",
            "tabela": tabela,
        }

    @classmethod
    async def _loop_polling(cls) -> None:
        while True:
            cls._cache_jogos = cls.buscar_fonte_externa()
            await asyncio.sleep(cls.POLLING_SEGUNDOS)

    @classmethod
    async def iniciar_polling_background(
        cls,
        alvos: Optional[List[str]] = None,
        intervalo_segundos: Optional[int] = None,
    ) -> None:
        if intervalo_segundos is not None:
            cls.POLLING_SEGUNDOS = max(5, int(intervalo_segundos))
        if cls._polling_task and not cls._polling_task.done():
            return
        cls._polling_task = asyncio.create_task(cls._loop_polling())


def obter_jogos_serie_a(
    aba: Optional[str] = None,
    rodada: Optional[int] = None,
) -> Dict[str, Any]:
    return SportsService.obter_brasileirao_2027(aba=aba, rodada=rodada)


def obter_jogos_serie_b(aba: Optional[str] = None) -> Dict[str, Any]:
    return {
        "competicao": "Campeonato Brasileiro Série B",
        "slug": "serie-b",
        "fonte": "espn",
        "aba": (aba or "todos").strip().lower(),
        "polling_segundos": SportsService.POLLING_SEGUNDOS,
        "total": 0,
        "contadores": {"todos": 0, "agendado": 0, "ao_vivo": 0, "encerrado": 0},
        "partidas": [],
    }


def obter_tabela_serie_a() -> Dict[str, Any]:
    return SportsService.obter_tabela_brasileirao_2027()

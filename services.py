from datetime import datetime, timezone, timedelta
import urllib.request
import unicodedata
import json

# Definição do fuso horário de Brasília (UTC-3)
BRT = timezone(timedelta(hours=-3))

# URL oficial da API pública da ESPN para a Série A
ESPN_BRASILEIRA_URL = "https://site.api.espn.com/apis/site/v2/sports/soccer/bra.1/scoreboard"

MAX_RODADAS = 38
RODADA_INICIAL_FOCO = 1
TEMPORADA_ALVO = 2027
APENAS_AGENDADOS_SEM_JOGOS_ATIVOS = True

ESCUDOS_SERIE_A_2027 = {
    "athletico-pr": "https://i.postimg.cc/fknsRKTd/athletico-paranaense-logo-png-seeklogo-361913.png",
    "athletico pr": "https://i.postimg.cc/fknsRKTd/athletico-paranaense-logo-png-seeklogo-361913.png",
    "athletico paranaense": "https://i.postimg.cc/fknsRKTd/athletico-paranaense-logo-png-seeklogo-361913.png",
    "cap": "https://i.postimg.cc/fknsRKTd/athletico-paranaense-logo-png-seeklogo-361913.png",
    "santos": "https://i.postimg.cc/jdLnwdq2/santos-fc.png",
    "santos fc": "https://i.postimg.cc/jdLnwdq2/santos-fc.png",
    "santos futebol clube": "https://i.postimg.cc/jdLnwdq2/santos-fc.png",
    "fluminense": "https://i.postimg.cc/fygGVvzP/Fluminense-FC-escudo.png",
    "fluminense fc": "https://i.postimg.cc/fygGVvzP/Fluminense-FC-escudo.png",
    "fluminense football club": "https://i.postimg.cc/fygGVvzP/Fluminense-FC-escudo.png",
    "mirassol": "https://i.postimg.cc/fyh36xn6/Mirassol-Futebol-Clube-logo-(3-stars).png",
    "mirassol fc": "https://i.postimg.cc/fyh36xn6/Mirassol-Futebol-Clube-logo-(3-stars).png",
    "mirassol futebol clube": "https://i.postimg.cc/fyh36xn6/Mirassol-Futebol-Clube-logo-(3-stars).png",
    "vasco": "https://i.postimg.cc/NF1Nc7y6/Gemini-Generated-Image-6066d5f7b5d85e61.png",
    "vasco da gama": "https://i.postimg.cc/NF1Nc7y6/Gemini-Generated-Image-6066d5f7b5d85e61.png",
    "cr vasco da gama": "https://i.postimg.cc/NF1Nc7y6/Gemini-Generated-Image-6066d5f7b5d85e61.png",
    "corinthians": "https://i.postimg.cc/xCLGJj9W/Corinthians-logo-escudo.png",
    "sc corinthians": "https://i.postimg.cc/xCLGJj9W/Corinthians-logo-escudo.png",
    "sport club corinthians paulista": "https://i.postimg.cc/xCLGJj9W/Corinthians-logo-escudo.png",
    "fortaleza": "https://i.postimg.cc/HxHDR2kH/fortaleza-esporte-clube-logo-png-seeklogo-281975.png",
    "fortaleza ec": "https://i.postimg.cc/HxHDR2kH/fortaleza-esporte-clube-logo-png-seeklogo-281975.png",
    "fortaleza esporte clube": "https://i.postimg.cc/HxHDR2kH/fortaleza-esporte-clube-logo-png-seeklogo-281975.png",
    "novorizontino": "https://i.postimg.cc/g0xbPQGY/images-removebg-preview.png",
    "gremio novorizontino": "https://i.postimg.cc/g0xbPQGY/images-removebg-preview.png",
    "novo horizontino": "https://i.postimg.cc/g0xbPQGY/images-removebg-preview.png",
    "coritiba": "https://i.postimg.cc/qRHbZ5RD/Gemini-Generated-Image-01898248ea932bfd.png",
    "coritiba fc": "https://i.postimg.cc/qRHbZ5RD/Gemini-Generated-Image-01898248ea932bfd.png",
    "coritiba foot ball club": "https://i.postimg.cc/qRHbZ5RD/Gemini-Generated-Image-01898248ea932bfd.png",
    "vila nova": "https://i.postimg.cc/W1nM0pqJ/db07ea497d7012235c90871e9450759e.png",
    "vila nova fc": "https://i.postimg.cc/W1nM0pqJ/db07ea497d7012235c90871e9450759e.png",
    "vila nova futebol clube": "https://i.postimg.cc/W1nM0pqJ/db07ea497d7012235c90871e9450759e.png",
}

ESTADOS_VISUAL_SERIE_A = {
    "PRE": {"cor_nome": "neutro", "cor_hex": "#64748B", "label": "Agendado"},
    "LIVE": {"cor_nome": "verde", "cor_hex": "#16A34A", "label": "Em andamento"},
    "INTERVALO": {"cor_nome": "amarelo", "cor_hex": "#EAB308", "label": "Intervalo em descanso"},
    "ENCERRADO": {"cor_nome": "gelo", "cor_hex": "#E2E8F0", "label": "Partida finalizada"},
}

JOGOS_BASE_BRASILEIRAO_2027 = [
    # 1.ª rodada
    {
        "id": "bra-2027-1r-01",
        "name": "Athletico-PR vs Santos",
        "rodada": 1,
        "temporada": 2027,
        "home_team": {
            "name": "Athletico-PR",
            "logo": ESCUDOS_SERIE_A_2027["athletico-pr"],
            "score": None,
        },
        "away_team": {
            "name": "Santos",
            "logo": ESCUDOS_SERIE_A_2027["santos"],
            "score": None,
        },
        "venue": "Arena da Baixada, Curitiba - PR",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": "2027-01-27T15:00:00-03:00",
        "timestamp": int(datetime(2027, 1, 27, 15, 0, tzinfo=BRT).timestamp()),
    },
    {
        "id": "bra-2027-1r-02",
        "name": "Fluminense vs Mirassol",
        "rodada": 1,
        "temporada": 2027,
        "home_team": {
            "name": "Fluminense",
            "logo": ESCUDOS_SERIE_A_2027["fluminense"],
            "score": None,
        },
        "away_team": {
            "name": "Mirassol",
            "logo": ESCUDOS_SERIE_A_2027["mirassol"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-1r-03",
        "name": "Vasco vs Corinthians",
        "rodada": 1,
        "temporada": 2027,
        "home_team": {
            "name": "Vasco da Gama",
            "logo": ESCUDOS_SERIE_A_2027["vasco da gama"],
            "score": None,
        },
        "away_team": {
            "name": "Corinthians",
            "logo": ESCUDOS_SERIE_A_2027["corinthians"],
            "score": None,
        },
        "venue": "São Januário, Rio de Janeiro - RJ",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-1r-04",
        "name": "Palmeiras vs Fortaleza",
        "rodada": 1,
        "temporada": 2027,
        "home_team": {"name": "Palmeiras", "logo": "", "score": None},
        "away_team": {
            "name": "Fortaleza",
            "logo": ESCUDOS_SERIE_A_2027["fortaleza"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-1r-05",
        "name": "São Paulo vs Bahia",
        "rodada": 1,
        "temporada": 2027,
        "home_team": {"name": "São Paulo", "logo": "", "score": None},
        "away_team": {"name": "Bahia", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-1r-06",
        "name": "Novorizontino vs Coritiba",
        "rodada": 1,
        "temporada": 2027,
        "home_team": {
            "name": "Novorizontino",
            "logo": ESCUDOS_SERIE_A_2027["novorizontino"],
            "score": None,
        },
        "away_team": {
            "name": "Coritiba",
            "logo": ESCUDOS_SERIE_A_2027["coritiba"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-1r-07",
        "name": "Atlético-MG vs Juventude",
        "rodada": 1,
        "temporada": 2027,
        "home_team": {"name": "Atlético-MG", "logo": "", "score": None},
        "away_team": {"name": "Juventude", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-1r-08",
        "name": "Grêmio vs Red Bull Bragantino",
        "rodada": 1,
        "temporada": 2027,
        "home_team": {"name": "Grêmio", "logo": "", "score": None},
        "away_team": {"name": "Red Bull Bragantino", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-1r-09",
        "name": "Vitória vs Cruzeiro",
        "rodada": 1,
        "temporada": 2027,
        "home_team": {"name": "Vitória", "logo": "", "score": None},
        "away_team": {"name": "Cruzeiro", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-1r-10",
        "name": "Vila Nova vs Flamengo",
        "rodada": 1,
        "temporada": 2027,
        "home_team": {
            "name": "Vila Nova",
            "logo": ESCUDOS_SERIE_A_2027["vila nova"],
            "score": None,
        },
        "away_team": {"name": "Flamengo", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    # 2.ª rodada
    {
        "id": "bra-2027-2r-01",
        "name": "Flamengo vs Athletico-PR",
        "rodada": 2,
        "temporada": 2027,
        "home_team": {"name": "Flamengo", "logo": "", "score": None},
        "away_team": {
            "name": "Athletico-PR",
            "logo": ESCUDOS_SERIE_A_2027["athletico-pr"],
            "score": None,
        },
        "venue": "Maracanã, Rio de Janeiro - RJ",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-2r-02",
        "name": "Red Bull Bragantino vs Vitória",
        "rodada": 2,
        "temporada": 2027,
        "home_team": {"name": "Red Bull Bragantino", "logo": "", "score": None},
        "away_team": {"name": "Vitória", "logo": "", "score": None},
        "venue": "Estádio Nabi Abi Chedid, Bragança Paulista - SP",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-2r-03",
        "name": "Corinthians vs Fluminense",
        "rodada": 2,
        "temporada": 2027,
        "home_team": {
            "name": "Corinthians",
            "logo": ESCUDOS_SERIE_A_2027["corinthians"],
            "score": None,
        },
        "away_team": {
            "name": "Fluminense",
            "logo": ESCUDOS_SERIE_A_2027["fluminense"],
            "score": None,
        },
        "venue": "Neo Química Arena, São Paulo - SP",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-2r-04",
        "name": "Santos vs Atlético-MG",
        "rodada": 2,
        "temporada": 2027,
        "home_team": {
            "name": "Santos",
            "logo": ESCUDOS_SERIE_A_2027["santos"],
            "score": None,
        },
        "away_team": {"name": "Atlético-MG", "logo": "", "score": None},
        "venue": "Vila Belmiro, Santos - SP",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-2r-05",
        "name": "Mirassol vs Grêmio",
        "rodada": 2,
        "temporada": 2027,
        "home_team": {
            "name": "Mirassol",
            "logo": ESCUDOS_SERIE_A_2027["mirassol"],
            "score": None,
        },
        "away_team": {"name": "Grêmio", "logo": "", "score": None},
        "venue": "Estádio Municipal José Maria de Campos Maia, Mirassol - SP",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-2r-06",
        "name": "Cruzeiro vs Palmeiras",
        "rodada": 2,
        "temporada": 2027,
        "home_team": {"name": "Cruzeiro", "logo": "", "score": None},
        "away_team": {"name": "Palmeiras", "logo": "", "score": None},
        "venue": "Mineirão, Belo Horizonte - MG",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-2r-07",
        "name": "Juventude vs São Paulo",
        "rodada": 2,
        "temporada": 2027,
        "home_team": {"name": "Juventude", "logo": "", "score": None},
        "away_team": {"name": "São Paulo", "logo": "", "score": None},
        "venue": "Estádio Alfredo Jaconi, Caxias do Sul - RS",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-2r-08",
        "name": "Coritiba vs Vasco",
        "rodada": 2,
        "temporada": 2027,
        "home_team": {
            "name": "Coritiba",
            "logo": ESCUDOS_SERIE_A_2027["coritiba"],
            "score": None,
        },
        "away_team": {
            "name": "Vasco da Gama",
            "logo": ESCUDOS_SERIE_A_2027["vasco da gama"],
            "score": None,
        },
        "venue": "Estádio Couto Pereira, Curitiba - PR",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-2r-09",
        "name": "Bahia vs Novorizontino",
        "rodada": 2,
        "temporada": 2027,
        "home_team": {"name": "Bahia", "logo": "", "score": None},
        "away_team": {
            "name": "Novorizontino",
            "logo": ESCUDOS_SERIE_A_2027["novorizontino"],
            "score": None,
        },
        "venue": "Arena Fonte Nova, Salvador - BA",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-2r-10",
        "name": "Fortaleza vs Vila Nova",
        "rodada": 2,
        "temporada": 2027,
        "home_team": {
            "name": "Fortaleza",
            "logo": ESCUDOS_SERIE_A_2027["fortaleza"],
            "score": None,
        },
        "away_team": {
            "name": "Vila Nova",
            "logo": ESCUDOS_SERIE_A_2027["vila nova"],
            "score": None,
        },
        "venue": "Arena Castelão, Fortaleza - CE",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    # 3.ª rodada (data-base de referência: 10 ou 11/02/2027, aguardando desmembramento)
    {
        "id": "bra-2027-3r-01",
        "name": "Fluminense vs Bahia",
        "rodada": 3,
        "temporada": 2027,
        "home_team": {
            "name": "Fluminense",
            "logo": ESCUDOS_SERIE_A_2027["fluminense"],
            "score": None,
        },
        "away_team": {"name": "Bahia", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-3r-02",
        "name": "Red Bull Bragantino vs Mirassol",
        "rodada": 3,
        "temporada": 2027,
        "home_team": {"name": "Red Bull Bragantino", "logo": "", "score": None},
        "away_team": {
            "name": "Mirassol",
            "logo": ESCUDOS_SERIE_A_2027["mirassol"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-3r-03",
        "name": "Palmeiras vs Vasco",
        "rodada": 3,
        "temporada": 2027,
        "home_team": {"name": "Palmeiras", "logo": "", "score": None},
        "away_team": {
            "name": "Vasco da Gama",
            "logo": ESCUDOS_SERIE_A_2027["vasco da gama"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-3r-04",
        "name": "São Paulo vs Cruzeiro",
        "rodada": 3,
        "temporada": 2027,
        "home_team": {"name": "São Paulo", "logo": "", "score": None},
        "away_team": {"name": "Cruzeiro", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-3r-05",
        "name": "Novorizontino vs Santos",
        "rodada": 3,
        "temporada": 2027,
        "home_team": {
            "name": "Novorizontino",
            "logo": ESCUDOS_SERIE_A_2027["novorizontino"],
            "score": None,
        },
        "away_team": {
            "name": "Santos",
            "logo": ESCUDOS_SERIE_A_2027["santos"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-3r-06",
        "name": "Atlético-MG vs Corinthians",
        "rodada": 3,
        "temporada": 2027,
        "home_team": {"name": "Atlético-MG", "logo": "", "score": None},
        "away_team": {
            "name": "Corinthians",
            "logo": ESCUDOS_SERIE_A_2027["corinthians"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-3r-07",
        "name": "Grêmio vs Flamengo",
        "rodada": 3,
        "temporada": 2027,
        "home_team": {"name": "Grêmio", "logo": "", "score": None},
        "away_team": {"name": "Flamengo", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-3r-08",
        "name": "Athletico-PR vs Juventude",
        "rodada": 3,
        "temporada": 2027,
        "home_team": {
            "name": "Athletico-PR",
            "logo": ESCUDOS_SERIE_A_2027["athletico-pr"],
            "score": None,
        },
        "away_team": {"name": "Juventude", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-3r-09",
        "name": "Vitória vs Vila Nova",
        "rodada": 3,
        "temporada": 2027,
        "home_team": {"name": "Vitória", "logo": "", "score": None},
        "away_team": {
            "name": "Vila Nova",
            "logo": ESCUDOS_SERIE_A_2027["vila nova"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-3r-10",
        "name": "Fortaleza vs Coritiba",
        "rodada": 3,
        "temporada": 2027,
        "home_team": {
            "name": "Fortaleza",
            "logo": ESCUDOS_SERIE_A_2027["fortaleza"],
            "score": None,
        },
        "away_team": {
            "name": "Coritiba",
            "logo": ESCUDOS_SERIE_A_2027["coritiba"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    # 4.ª rodada completa (referência: 17 ou 18/02/2027, aguardando desmembramento)
    {
        "id": "bra-2027-4r-01",
        "name": "Flamengo vs Fortaleza",
        "rodada": 4,
        "temporada": 2027,
        "home_team": {"name": "Flamengo", "logo": "", "score": None},
        "away_team": {
            "name": "Fortaleza",
            "logo": ESCUDOS_SERIE_A_2027["fortaleza"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-4r-02",
        "name": "Vasco vs Novorizontino",
        "rodada": 4,
        "temporada": 2027,
        "home_team": {
            "name": "Vasco da Gama",
            "logo": ESCUDOS_SERIE_A_2027["vasco da gama"],
            "score": None,
        },
        "away_team": {
            "name": "Novorizontino",
            "logo": ESCUDOS_SERIE_A_2027["novorizontino"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-4r-03",
        "name": "Corinthians vs Red Bull Bragantino",
        "rodada": 4,
        "temporada": 2027,
        "home_team": {
            "name": "Corinthians",
            "logo": ESCUDOS_SERIE_A_2027["corinthians"],
            "score": None,
        },
        "away_team": {"name": "Red Bull Bragantino", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-4r-04",
        "name": "Santos vs Vitória",
        "rodada": 4,
        "temporada": 2027,
        "home_team": {
            "name": "Santos",
            "logo": ESCUDOS_SERIE_A_2027["santos"],
            "score": None,
        },
        "away_team": {"name": "Vitória", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-4r-05",
        "name": "Mirassol vs São Paulo",
        "rodada": 4,
        "temporada": 2027,
        "home_team": {
            "name": "Mirassol Futebol Clube",
            "logo": ESCUDOS_SERIE_A_2027["mirassol"],
            "score": None,
        },
        "away_team": {"name": "São Paulo Futebol Clube", "logo": "", "score": None},
        "venue": "Estádio Municipal José Maria de Campos Maia, Mirassol - SP",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-4r-06",
        "name": "Cruzeiro vs Fluminense",
        "rodada": 4,
        "temporada": 2027,
        "home_team": {"name": "Cruzeiro Esporte Clube", "logo": "", "score": None},
        "away_team": {
            "name": "Fluminense Football Club",
            "logo": ESCUDOS_SERIE_A_2027["fluminense"],
            "score": None,
        },
        "venue": "Mineirão, Belo Horizonte - MG",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-4r-07",
        "name": "Juventude vs Palmeiras",
        "rodada": 4,
        "temporada": 2027,
        "home_team": {"name": "Esporte Clube Juventude", "logo": "", "score": None},
        "away_team": {"name": "Sociedade Esportiva Palmeiras", "logo": "", "score": None},
        "venue": "Estádio Alfredo Jaconi, Caxias do Sul - RS",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-4r-08",
        "name": "Coritiba vs Grêmio",
        "rodada": 4,
        "temporada": 2027,
        "home_team": {
            "name": "Coritiba Foot Ball Club",
            "logo": ESCUDOS_SERIE_A_2027["coritiba"],
            "score": None,
        },
        "away_team": {"name": "Grêmio Foot-Ball Porto Alegrense", "logo": "", "score": None},
        "venue": "Estádio Major Antônio Couto Pereira, Curitiba - PR",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-4r-09",
        "name": "Bahia vs Atlético-MG",
        "rodada": 4,
        "temporada": 2027,
        "home_team": {"name": "Esporte Clube Bahia", "logo": "", "score": None},
        "away_team": {"name": "Clube Atlético Mineiro", "logo": "", "score": None},
        "venue": "Arena Fonte Nova, Salvador - BA",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-4r-10",
        "name": "Vila Nova vs Athletico-PR",
        "rodada": 4,
        "temporada": 2027,
        "home_team": {
            "name": "Vila Nova",
            "logo": ESCUDOS_SERIE_A_2027["vila nova"],
            "score": None,
        },
        "away_team": {
            "name": "Athletico-PR",
            "logo": ESCUDOS_SERIE_A_2027["athletico-pr"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    # 5.ª rodada completa (referência: 10 ou 11/03/2027, aguardando desmembramento)
    {
        "id": "bra-2027-5r-01",
        "name": "Fluminense vs Grêmio",
        "rodada": 5,
        "temporada": 2027,
        "home_team": {
            "name": "Fluminense",
            "logo": ESCUDOS_SERIE_A_2027["fluminense"],
            "score": None,
        },
        "away_team": {"name": "Grêmio", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-5r-02",
        "name": "Vasco vs Flamengo",
        "rodada": 5,
        "temporada": 2027,
        "home_team": {
            "name": "Vasco da Gama",
            "logo": ESCUDOS_SERIE_A_2027["vasco da gama"],
            "score": None,
        },
        "away_team": {"name": "Flamengo", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-5r-03",
        "name": "Palmeiras vs Mirassol",
        "rodada": 5,
        "temporada": 2027,
        "home_team": {"name": "Palmeiras", "logo": "", "score": None},
        "away_team": {
            "name": "Mirassol",
            "logo": ESCUDOS_SERIE_A_2027["mirassol"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-5r-04",
        "name": "São Paulo vs Corinthians",
        "rodada": 5,
        "temporada": 2027,
        "home_team": {"name": "São Paulo", "logo": "", "score": None},
        "away_team": {
            "name": "Corinthians",
            "logo": ESCUDOS_SERIE_A_2027["corinthians"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-5r-05",
        "name": "Novorizontino vs Red Bull Bragantino",
        "rodada": 5,
        "temporada": 2027,
        "home_team": {
            "name": "Novorizontino",
            "logo": ESCUDOS_SERIE_A_2027["novorizontino"],
            "score": None,
        },
        "away_team": {"name": "Red Bull Bragantino", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-5r-06",
        "name": "Atlético-MG vs Cruzeiro",
        "rodada": 5,
        "temporada": 2027,
        "home_team": {"name": "Atlético-MG", "logo": "", "score": None},
        "away_team": {"name": "Cruzeiro", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-5r-07",
        "name": "Juventude vs Vila Nova",
        "rodada": 5,
        "temporada": 2027,
        "home_team": {"name": "Juventude", "logo": "", "score": None},
        "away_team": {
            "name": "Vila Nova",
            "logo": ESCUDOS_SERIE_A_2027["vila nova"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-5r-08",
        "name": "Athletico-PR vs Coritiba",
        "rodada": 5,
        "temporada": 2027,
        "home_team": {
            "name": "Athletico-PR",
            "logo": ESCUDOS_SERIE_A_2027["athletico-pr"],
            "score": None,
        },
        "away_team": {
            "name": "Coritiba",
            "logo": ESCUDOS_SERIE_A_2027["coritiba"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-5r-09",
        "name": "Bahia vs Vitória",
        "rodada": 5,
        "temporada": 2027,
        "home_team": {"name": "Bahia", "logo": "", "score": None},
        "away_team": {"name": "Vitória", "logo": "", "score": None},
        "venue": "Arena Fonte Nova, Salvador - BA",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-5r-10",
        "name": "Fortaleza vs Santos",
        "rodada": 5,
        "temporada": 2027,
        "home_team": {
            "name": "Fortaleza",
            "logo": ESCUDOS_SERIE_A_2027["fortaleza"],
            "score": None,
        },
        "away_team": {
            "name": "Santos",
            "logo": ESCUDOS_SERIE_A_2027["santos"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    # 6.ª rodada completa (aguardando desmembramento oficial da CBF)
    {
        "id": "bra-2027-6r-01",
        "name": "Flamengo vs Juventude",
        "rodada": 6,
        "temporada": 2027,
        "home_team": {"name": "Flamengo", "logo": "", "score": None},
        "away_team": {"name": "Juventude", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-6r-02",
        "name": "Red Bull Bragantino vs Coritiba",
        "rodada": 6,
        "temporada": 2027,
        "home_team": {"name": "Red Bull Bragantino", "logo": "", "score": None},
        "away_team": {
            "name": "Coritiba",
            "logo": ESCUDOS_SERIE_A_2027["coritiba"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-6r-03",
        "name": "Corinthians vs Novorizontino",
        "rodada": 6,
        "temporada": 2027,
        "home_team": {
            "name": "Corinthians",
            "logo": ESCUDOS_SERIE_A_2027["corinthians"],
            "score": None,
        },
        "away_team": {
            "name": "Novorizontino",
            "logo": ESCUDOS_SERIE_A_2027["novorizontino"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-6r-04",
        "name": "Santos vs Palmeiras",
        "rodada": 6,
        "temporada": 2027,
        "home_team": {
            "name": "Santos",
            "logo": ESCUDOS_SERIE_A_2027["santos"],
            "score": None,
        },
        "away_team": {"name": "Palmeiras", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-6r-05",
        "name": "Mirassol vs Fortaleza",
        "rodada": 6,
        "temporada": 2027,
        "home_team": {
            "name": "Mirassol",
            "logo": ESCUDOS_SERIE_A_2027["mirassol"],
            "score": None,
        },
        "away_team": {
            "name": "Fortaleza",
            "logo": ESCUDOS_SERIE_A_2027["fortaleza"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-6r-06",
        "name": "Cruzeiro vs Bahia",
        "rodada": 6,
        "temporada": 2027,
        "home_team": {"name": "Cruzeiro", "logo": "", "score": None},
        "away_team": {"name": "Bahia", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-6r-07",
        "name": "Grêmio vs Atlético-MG",
        "rodada": 6,
        "temporada": 2027,
        "home_team": {"name": "Grêmio", "logo": "", "score": None},
        "away_team": {"name": "Atlético-MG", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-6r-08",
        "name": "Athletico-PR vs Fluminense",
        "rodada": 6,
        "temporada": 2027,
        "home_team": {
            "name": "Athletico-PR",
            "logo": ESCUDOS_SERIE_A_2027["athletico-pr"],
            "score": None,
        },
        "away_team": {
            "name": "Fluminense",
            "logo": ESCUDOS_SERIE_A_2027["fluminense"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-6r-09",
        "name": "Vitória vs São Paulo",
        "rodada": 6,
        "temporada": 2027,
        "home_team": {"name": "Vitória", "logo": "", "score": None},
        "away_team": {"name": "São Paulo", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-6r-10",
        "name": "Vila Nova vs Vasco",
        "rodada": 6,
        "temporada": 2027,
        "home_team": {
            "name": "Vila Nova",
            "logo": ESCUDOS_SERIE_A_2027["vila nova"],
            "score": None,
        },
        "away_team": {
            "name": "Vasco da Gama",
            "logo": ESCUDOS_SERIE_A_2027["vasco da gama"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    # 7.ª rodada completa (previsão base: 20 e 21/03/2027, aguardando desmembramento da CBF)
    {
        "id": "bra-2027-7r-01",
        "name": "Fluminense vs Vila Nova",
        "rodada": 7,
        "temporada": 2027,
        "home_team": {
            "name": "Fluminense",
            "logo": ESCUDOS_SERIE_A_2027["fluminense"],
            "score": None,
        },
        "away_team": {
            "name": "Vila Nova",
            "logo": ESCUDOS_SERIE_A_2027["vila nova"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-7r-02",
        "name": "Vasco vs Athletico-PR",
        "rodada": 7,
        "temporada": 2027,
        "home_team": {
            "name": "Vasco da Gama",
            "logo": ESCUDOS_SERIE_A_2027["vasco da gama"],
            "score": None,
        },
        "away_team": {
            "name": "Athletico-PR",
            "logo": ESCUDOS_SERIE_A_2027["athletico-pr"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-7r-03",
        "name": "Palmeiras vs Flamengo",
        "rodada": 7,
        "temporada": 2027,
        "home_team": {"name": "Palmeiras", "logo": "", "score": None},
        "away_team": {"name": "Flamengo", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-7r-04",
        "name": "São Paulo vs Grêmio",
        "rodada": 7,
        "temporada": 2027,
        "home_team": {"name": "São Paulo", "logo": "", "score": None},
        "away_team": {"name": "Grêmio", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-7r-05",
        "name": "Novorizontino vs Vitória",
        "rodada": 7,
        "temporada": 2027,
        "home_team": {
            "name": "Novorizontino",
            "logo": ESCUDOS_SERIE_A_2027["novorizontino"],
            "score": None,
        },
        "away_team": {"name": "Vitória", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-7r-06",
        "name": "Atlético-MG vs Red Bull Bragantino",
        "rodada": 7,
        "temporada": 2027,
        "home_team": {"name": "Atlético-MG", "logo": "", "score": None},
        "away_team": {"name": "Red Bull Bragantino", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-7r-07",
        "name": "Juventude vs Cruzeiro",
        "rodada": 7,
        "temporada": 2027,
        "home_team": {"name": "Juventude", "logo": "", "score": None},
        "away_team": {"name": "Cruzeiro", "logo": "", "score": None},
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-7r-08",
        "name": "Coritiba vs Mirassol",
        "rodada": 7,
        "temporada": 2027,
        "home_team": {
            "name": "Coritiba",
            "logo": ESCUDOS_SERIE_A_2027["coritiba"],
            "score": None,
        },
        "away_team": {
            "name": "Mirassol",
            "logo": ESCUDOS_SERIE_A_2027["mirassol"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-7r-09",
        "name": "Bahia vs Santos",
        "rodada": 7,
        "temporada": 2027,
        "home_team": {"name": "Bahia", "logo": "", "score": None},
        "away_team": {
            "name": "Santos",
            "logo": ESCUDOS_SERIE_A_2027["santos"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
    {
        "id": "bra-2027-7r-10",
        "name": "Fortaleza vs Corinthians",
        "rodada": 7,
        "temporada": 2027,
        "home_team": {
            "name": "Fortaleza",
            "logo": ESCUDOS_SERIE_A_2027["fortaleza"],
            "score": None,
        },
        "away_team": {
            "name": "Corinthians",
            "logo": ESCUDOS_SERIE_A_2027["corinthians"],
            "score": None,
        },
        "venue": "A definir",
        "status": "PRE",
        "status_text": "Agendado",
        "clock": None,
        "goals": [],
        "last_goal": None,
        "last_goal_scorer": None,
        "date": None,
        "timestamp": 0,
    },
]


def fetch_espn_data(url):
    """Busca dados atualizados da API da ESPN sem cache."""
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0",
                "Cache-Control": "no-cache",
                "Pragma": "no-cache",
            },
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            if response.status == 200:
                return json.loads(response.read().decode("utf-8"))
    except Exception as e:
        print(f"Erro na requisição para {url}: {e}")
    return {}


def _normalizar_texto(txt):
    """Remove acentos e padroniza nomes de times para evitar duplicados."""
    if not txt:
        return ""
    nfkd = unicodedata.normalize("NFKD", str(txt).lower().strip())
    limpo = "".join(c for c in nfkd if not unicodedata.combining(c))
    aliases = {
        "athletico paranaense": "athletico-pr",
        "athletico pr": "athletico-pr",
        "cap": "athletico-pr",
        "ec vitoria": "vitoria",
        "vasco": "vasco da gama",
        "cr vasco da gama": "vasco da gama",
        "bragantino": "red bull bragantino",
        "santos fc": "santos",
        "santos futebol clube": "santos",
        "fluminense fc": "fluminense",
        "fluminense football club": "fluminense",
        "mirassol fc": "mirassol",
        "mirassol futebol clube": "mirassol",
        "sc corinthians": "corinthians",
        "sport club corinthians paulista": "corinthians",
        "fortaleza ec": "fortaleza",
        "fortaleza esporte clube": "fortaleza",
        "gremio novorizontino": "novorizontino",
        "novo horizontino": "novorizontino",
        "coritiba fc": "coritiba",
        "coritiba foot ball club": "coritiba",
        "vila nova fc": "vila nova",
        "vila nova futebol clube": "vila nova",
    }
    return aliases.get(limpo, limpo)


def _resolver_escudo_serie_a(nome, fallback=""):
    chave = _normalizar_texto(nome)
    if chave in ESCUDOS_SERIE_A_2027:
        return ESCUDOS_SERIE_A_2027[chave]
    return fallback or ""


def _parse_iso_brt(date_str):
    if not date_str:
        return None
    try:
        return datetime.fromisoformat(str(date_str).replace("Z", "+00:00")).astimezone(BRT)
    except Exception:
        return None


def _chave_confronto(match):
    """Gera chave única (times ordenados + data BRT) para eliminar jogos duplicados."""
    home = _normalizar_texto((match.get("home_team") or {}).get("name"))
    away = _normalizar_texto((match.get("away_team") or {}).get("name"))
    times_ord = tuple(sorted([home, away]))

    dt_brt = _parse_iso_brt(match.get("date"))
    dia_brt = dt_brt.strftime("%Y-%m-%d") if dt_brt else str(match.get("date") or "")[:10]
    return (times_ord, dia_brt)


def _inferir_rodada_por_data(date_str, rodada_espn=None):
    """Mantém a rodada informada quando disponível e respeita o intervalo 1..38."""
    if rodada_espn:
        try:
            return max(1, min(MAX_RODADAS, int(rodada_espn)))
        except (TypeError, ValueError):
            pass

    dt_brt = _parse_iso_brt(date_str)
    if dt_brt and dt_brt.year == 2026:
        data_jogo = dt_brt.date()
        if data_jogo <= datetime(2026, 11, 20).date():
            return 35
        if data_jogo <= datetime(2026, 11, 24).date():
            return 36
        if data_jogo <= datetime(2026, 11, 30).date():
            return 37
        return 38
    return RODADA_INICIAL_FOCO


def _timestamp_jogo(date_str):
    """Retorna timestamp inteiro para ordenação cronológica estável."""
    dt_brt = _parse_iso_brt(date_str)
    return int(dt_brt.timestamp()) if dt_brt else 0


def formatar_status_tempo(date_str, state, status_detail):
    """Formata datas de jogos agendados (PRE) em BRT."""
    if state != "pre" or not date_str:
        return status_detail or "Agendado"

    dt_jogo_brt = _parse_iso_brt(date_str)
    if not dt_jogo_brt:
        return status_detail or "Agendado"

    agora_brt = datetime.now(BRT)
    delta_dias = (dt_jogo_brt.date() - agora_brt.date()).days
    hora_minuto = dt_jogo_brt.strftime("%H:%M")

    if delta_dias == 0:
        return f"Hoje às {hora_minuto}"
    if delta_dias == 1:
        return f"Amanhã às {hora_minuto}"
    return dt_jogo_brt.strftime("%d/%m às %H:%M")


def _verificar_intervalo_espn(status_info):
    """Consulta estritamente os campos da ESPN para confirmar intervalo."""
    status_type = status_info.get("type", {})
    state = (status_type.get("state") or "").lower()
    if state not in ("in", "halftime"):
        return False

    type_name = (status_type.get("name") or "").upper()
    description = (status_type.get("description") or "").strip().lower()
    detail = (status_type.get("detail") or "").strip().lower()
    short_detail = (status_type.get("shortDetail") or "").strip().lower()

    if type_name == "STATUS_HALFTIME":
        return True

    termos_exatos = {"halftime", "half time", "intervalo", "ht", "intervalo em descanso"}
    return (
        description in termos_exatos
        or detail in termos_exatos
        or short_detail in termos_exatos
    )


def _extrair_gols_espn(competition, competitors):
    """Extrai lista de gols com autor, minuto e time a partir do JSON da ESPN."""
    mapa_times = {}
    for comp in competitors:
        team_id = str((comp.get("team") or {}).get("id") or "")
        team_name = (comp.get("team") or {}).get("displayName") or (comp.get("team") or {}).get("name") or ""
        if team_id:
            mapa_times[team_id] = team_name

    gols = []
    for comp in competitors:
        team_name = (comp.get("team") or {}).get("displayName") or (comp.get("team") or {}).get("name") or ""
        for scorer in comp.get("goalScorers") or []:
            athlete = ((scorer.get("athlete") or {}).get("displayName") or "").strip()
            clock = ((scorer.get("clock") or {}).get("displayValue") or "").strip()
            if athlete:
                gols.append({
                    "jogador": athlete,
                    "autor": athlete,
                    "minuto": clock or None,
                    "time": team_name,
                })

    if gols:
        return gols

    for detail in competition.get("details") or []:
        if not detail.get("scoringPlay"):
            continue
        texto = (detail.get("text") or "").strip()
        clock = ((detail.get("clock") or {}).get("displayValue") or "").strip()
        team_id = str(((detail.get("team") or {}).get("id")) or "")
        team_name = mapa_times.get(team_id, "")
        athletes = detail.get("athletesInvolved") or []
        autor = ((athletes[0] or {}).get("displayName") or texto).strip()
        if autor:
            gols.append({
                "jogador": autor,
                "autor": autor,
                "minuto": clock or None,
                "time": team_name,
            })

    return gols


def _aplicar_janela_e_estado_geral(match, agora_brt=None):
    """
    Regra geral para todos os jogos:
    - Quando APENAS_AGENDADOS_SEM_JOGOS_ATIVOS é True: mantém tudo em PRE / 'agendado'
      com abas 'ao_vivo' e 'encerrado' vazias.
    - Quando False: 10 min antes -> LIVE; intervalo -> INTERVALO; encerrado -> ENCERRADO.
    """
    agora = agora_brt or datetime.now(BRT)
    dt_jogo = _parse_iso_brt(match.get("date"))
    status_atual = str(match.get("status") or "PRE").upper()
    completed = bool(match.get("completed", False))

    if APENAS_AGENDADOS_SEM_JOGOS_ATIVOS:
        estado = "PRE"
        texto = formatar_status_tempo(match.get("date"), "pre", match.get("status_text"))
        match["completed"] = False
        match["clock"] = None
        match["goals"] = []
        match["home_team"] = {
            **dict(match.get("home_team") or {}),
            "score": None,
        }
        match["away_team"] = {
            **dict(match.get("away_team") or {}),
            "score": None,
        }
    elif completed or status_atual == "ENCERRADO":
        estado = "ENCERRADO"
        texto = "Partida finalizada"
    elif status_atual == "INTERVALO":
        estado = "INTERVALO"
        texto = "Intervalo em descanso"
    elif status_atual == "LIVE":
        estado = "LIVE"
        texto = match.get("clock") or match.get("status_text") or "Em andamento"
    else:
        entrou_janela_10m = bool(dt_jogo and agora >= (dt_jogo - timedelta(minutes=10)))
        if entrou_janela_10m:
            estado = "LIVE"
            if dt_jogo and agora < dt_jogo:
                segundos = max(0, int((dt_jogo - agora).total_seconds()))
                minutos = (segundos + 59) // 60
                texto = f"Começa em {minutos} min"
            else:
                texto = match.get("clock") or "Em andamento"
        else:
            estado = "PRE"
            texto = formatar_status_tempo(match.get("date"), "pre", match.get("status_text"))

    visual = ESTADOS_VISUAL_SERIE_A[estado]
    match["status"] = estado
    match["aba"] = "encerrado" if estado == "ENCERRADO" else ("ao_vivo" if estado in ("LIVE", "INTERVALO") else "agendado")
    match["status_text"] = texto
    match["cor_status"] = visual["cor_nome"]
    match["cor_hex"] = visual["cor_hex"]

    gols = list(match.get("goals") or [])
    match["goals"] = gols
    match["last_goal"] = gols[-1] if gols else None
    match["last_goal_scorer"] = gols[-1]["jogador"] if gols else None

    for lado in ("home_team", "away_team"):
        time_obj = dict(match.get(lado) or {})
        time_obj["logo"] = _resolver_escudo_serie_a(time_obj.get("name"), time_obj.get("logo", ""))
        match[lado] = time_obj

    return match


def _extrair_rodada_espn(data, event=None):
    """Extrai o número da rodada da Série A na ESPN garantindo o intervalo 1..38."""
    rodada = None
    if isinstance(event, dict):
        week = event.get("week") or {}
        if isinstance(week, dict) and week.get("number"):
            rodada = week.get("number")

    if not rodada and isinstance(data, dict):
        week = data.get("week") or {}
        if isinstance(week, dict) and week.get("number"):
            rodada = week.get("number")
        elif data.get("leagues"):
            league_week = (data["leagues"][0].get("season") or {}).get("type", {})
            if isinstance(league_week, dict) and league_week.get("week"):
                rodada = league_week.get("week")

    try:
        rodada_int = int(rodada)
        return max(1, min(MAX_RODADAS, rodada_int))
    except (TypeError, ValueError):
        return None


def calcular_rodada_atual_serie_a(matches, data_espn=None):
    """Calcula automaticamente a rodada atual da Série A mantendo jogos pendentes."""
    rodada_fonte = _extrair_rodada_espn(data_espn) or RODADA_INICIAL_FOCO
    jogos_validos = [m for m in matches if m.get("rodada")]

    if not jogos_validos:
        return max(1, min(MAX_RODADAS, rodada_fonte))

    rodadas_presentes = sorted({int(m["rodada"]) for m in jogos_validos})
    for r in rodadas_presentes:
        jogos_da_rodada = [m for m in jogos_validos if int(m["rodada"]) == r]
        if any(m.get("status") in ("LIVE", "INTERVALO", "PRE") for m in jogos_da_rodada):
            return max(1, min(MAX_RODADAS, r))

    return max(1, min(MAX_RODADAS, max(rodadas_presentes)))


def parse_espn_matches(data, rodada_padrao=None):
    """Processa o JSON da ESPN da Série A com janela de 10m, acréscimos, gols e estados visuais."""
    matches = []
    if not data or not isinstance(data, dict) or "events" not in data:
        return matches

    rodada_geral = _extrair_rodada_espn(data) or rodada_padrao
    agora_brt = datetime.now(BRT)

    for event in data.get("events", []):
        try:
            match_id = str(event.get("id", ""))
            name = event.get("name", "")
            date_str = event.get("date", "")
            dt_brt = _parse_iso_brt(date_str)
            if APENAS_AGENDADOS_SEM_JOGOS_ATIVOS and dt_brt and dt_brt.year < TEMPORADA_ALVO:
                continue

            rodada_espn = _extrair_rodada_espn(data, event) or rodada_geral
            rodada_evento = _inferir_rodada_por_data(date_str, rodada_espn)

            status_info = event.get("status", {})
            status_type = status_info.get("type", {})
            state = (status_type.get("state") or "pre").lower()
            completed = bool(status_type.get("completed", False))
            no_intervalo = _verificar_intervalo_espn(status_info)
            clock_raw = (
                status_info.get("displayClock")
                or status_type.get("shortDetail")
                or status_type.get("detail")
                or ""
            )

            if completed or state == "post":
                status_code = "ENCERRADO"
                status_detail = "Partida finalizada"
            elif no_intervalo:
                status_code = "INTERVALO"
                status_detail = "Intervalo em descanso"
            elif state == "in":
                status_code = "LIVE"
                status_detail = clock_raw or "Em andamento"
            else:
                status_code = "PRE"
                status_detail = status_type.get("detail") or status_type.get("description", "")

            competitions = event.get("competitions", [])
            if not competitions:
                continue

            competition = competitions[0]
            competitors = competition.get("competitors", [])
            venue = ((competition.get("venue") or {}).get("fullName")) or "Estádio a definir"

            home_team = None
            away_team = None

            for comp in competitors:
                team_data = comp.get("team", {})
                team_name = team_data.get("displayName") or team_data.get("name", "Time")
                team_info = {
                    "name": team_name,
                    "logo": _resolver_escudo_serie_a(team_name, team_data.get("logo", "")),
                    "score": None if status_code == "PRE" else str(comp.get("score", "0")),
                }
                if comp.get("homeAway") == "home":
                    home_team = team_info
                else:
                    away_team = team_info

            goals = _extrair_gols_espn(competition, competitors)
            partida = {
                "id": match_id,
                "name": name,
                "date": date_str,
                "timestamp": _timestamp_jogo(date_str),
                "rodada": rodada_evento,
                "venue": venue,
                "completed": completed or state == "post",
                "status": status_code,
                "status_text": status_detail,
                "clock": clock_raw or None,
                "goals": goals,
                "home_team": home_team,
                "away_team": away_team,
            }
            matches.append(_aplicar_janela_e_estado_geral(partida, agora_brt=agora_brt))
        except Exception:
            continue

    return matches


def _buscar_jogos_espn_serie_a():
    """Busca jogos atuais da Série A na ESPN sem duplicar."""
    acumulado = []
    ids_vistos = set()
    confrontos_vistos = set()

    raw_principal = fetch_espn_data(ESPN_BRASILEIRA_URL)
    for m in parse_espn_matches(raw_principal):
        chave = _chave_confronto(m)
        if m["id"] and m["id"] not in ids_vistos and chave not in confrontos_vistos:
            acumulado.append(m)
            ids_vistos.add(m["id"])
            confrontos_vistos.add(chave)

    return acumulado, raw_principal


def obter_jogos_serie_a():
    """Retorna os jogos da Série A 2027 (1.ª a 7.ª rodadas base) mesclados com a ESPN."""
    try:
        matches_espn, raw_principal = _buscar_jogos_espn_serie_a()
        agora_brt = datetime.now(BRT)

        matches = []
        ids_vistos = set()
        confrontos_vistos = set()

        for base in JOGOS_BASE_BRASILEIRAO_2027:
            item = json.loads(json.dumps(base))
            chave = _chave_confronto(item)

            if not APENAS_AGENDADOS_SEM_JOGOS_ATIVOS:
                for espn_match in matches_espn:
                    if _chave_confronto(espn_match) == chave:
                        item["status"] = espn_match["status"]
                        item["completed"] = espn_match.get("completed", False)
                        item["clock"] = espn_match.get("clock")
                        item["status_text"] = espn_match.get("status_text")
                        item["goals"] = espn_match.get("goals") or []
                        if espn_match.get("date"):
                            item["date"] = espn_match["date"]
                            item["timestamp"] = _timestamp_jogo(espn_match["date"])
                        if espn_match.get("venue") and espn_match["venue"] != "Estádio a definir":
                            item["venue"] = espn_match["venue"]
                        if espn_match.get("home_team") and espn_match["home_team"].get("score") is not None:
                            item["home_team"]["score"] = espn_match["home_team"]["score"]
                        if espn_match.get("away_team") and espn_match["away_team"].get("score") is not None:
                            item["away_team"]["score"] = espn_match["away_team"]["score"]
                        break

            item = _aplicar_janela_e_estado_geral(item, agora_brt=agora_brt)
            matches.append(item)
            ids_vistos.add(item["id"])
            confrontos_vistos.add(chave)

        if not APENAS_AGENDADOS_SEM_JOGOS_ATIVOS:
            for m in matches_espn:
                chave = _chave_confronto(m)
                if m["id"] not in ids_vistos and chave not in confrontos_vistos:
                    matches.append(_aplicar_janela_e_estado_geral(m, agora_brt=agora_brt))
                    ids_vistos.add(m["id"])
                    confrontos_vistos.add(chave)

        rodada_atual = calcular_rodada_atual_serie_a(matches, raw_principal)
        for m in matches:
            m["rodada_atual"] = rodada_atual

        matches.sort(
            key=lambda item: (
                int(item.get("rodada") or 1),
                0 if item.get("timestamp") else 1,
                int(item.get("timestamp") or 0),
                item.get("id") or "",
            )
        )
        return matches
    except Exception as e:
        print(f"Erro em obter_jogos_serie_a: {e}")
        return []


def obter_jogos_serie_a_por_abas():
    """Retorna as abas separadas: apenas 'agendado' populado; 'ao_vivo' e 'encerrado' vazios."""
    matches = obter_jogos_serie_a()
    return {
        "agendado": [m for m in matches if m.get("aba") == "agendado"],
        "ao_vivo": [m for m in matches if m.get("aba") == "ao_vivo"],
        "encerrado": [m for m in matches if m.get("aba") == "encerrado"],
    }


def obter_rodada_atual_serie_a():
    """Retorna o número inteiro da rodada atual da Série A."""
    matches = obter_jogos_serie_a()
    if matches and matches[0].get("rodada_atual"):
        return matches[0]["rodada_atual"]
    return RODADA_INICIAL_FOCO


def obter_jogos_serie_b():
    """Mantida apenas para compatibilidade de importação no main.py."""
    return []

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
}

ESTADIOS_MANDANTES: Dict[str, str] = {
    "flamengo": "Maracanã, Rio de Janeiro - RJ",
    "vasco": "São Januário, Rio de Janeiro - RJ",
    "vasco da gama": "São Januário, Rio de Janeiro - RJ",
    "palmeiras": "Allianz Parque, São Paulo - SP",
    "santos": "Vila Belmiro, Santos - SP",
    "novorizontino": "Estádio Jorge Ismael de Biasi, Novo Horizonte - SP",
    "atlético-mg": "Arena MRV, Belo Horizonte - MG",
    "juventude": "Estádio Alfredo Jaconi, Caxias do Sul - RS",
    "coritiba": "Estádio Couto Pereira, Curitiba - PR",
    "bahia": "Casa de Apostas Arena Fonte Nova, Salvador - BA",
    "fortaleza": "Arena Castelão, Fortaleza - CE",
    "fluminense": "Maracanã, Rio de Janeiro - RJ",
    "red bull bragantino": "Estádio Nabi Abi Chedid, Bragança Paulista - SP",
    "corinthians": "Neo Química Arena, São Paulo - SP",
    "são paulo": "Morumbi, São Paulo - SP",
    "mirassol": "Estádio José Maria de Campos Maia, Mirassol - SP",
    "cruzeiro": "Mineirão, Belo Horizonte - MG",
    "grêmio": "Arena do Grêmio, Porto Alegre - RS",
    "athletico-pr": "Ligga Arena, Curitiba - PR",
    "athletico paranaense": "Ligga Arena, Curitiba - PR",
    "vitória": "Barradão, Salvador - BA",
    "vila nova": "Estádio Serra Dourada, Goiânia - GO",
    "vila nova fc": "Estádio Serra Dourada, Goiânia - GO",
}

_CONFRONTOS_BRASILEIRAO_R10: List[Tuple[str, str]] = [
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
]

JOGOS_BRASILEIRAO_2027_R10: List[Dict[str, Any]] = [
    {
        "id": f"brasileirao-2027-r10-{idx + 1}",
        "name": f"{mandante} vs {visitante}",
        "competicao": "Campeonato Brasileiro Série A",
        "fase": "Pontos Corridos",
        "status_fase": "horario_a_confirmar",
        "rodada": "10ª Rodada",
        "janela_rodada": "10, 11 e 12/4/2027",
        "permite_prorrogacao": False,
        "permite_penaltis": False,
        "data_hora": None,
        "data_texto": "A confirmar",
        "estadio": ESTADIOS_MANDANTES.get(mandante.strip().lower(), ""),
        "mandante": mandante,
        "visitante": visitante,
        "escudo_mandante": ESCUDOS_CLUBES.get(mandante.strip().lower()),
        "escudo_visitante": ESCUDOS_CLUBES.get(visitante.strip().lower()),
        "home_logo": ESCUDOS_CLUBES.get(mandante.strip().lower()),
        "away_logo": ESCUDOS_CLUBES.get(visitante.strip().lower()),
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
    for idx, (mandante, visitante) in enumerate(_CONFRONTOS_BRASILEIRAO_R10)
]

STATUS_ENCERRADOS_FONTE = {
    "encerrado",
    "finalizado",
    "ft",
    "status_final",
    "status_full_time",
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
        if min_num is not None and min_num > 45:
            return ("ao_vivo", "Acréscimos 1ºT", "#16A34A")
        rotulo = "Acréscimos 1ºT" if tem_acrescimo else "1º Tempo"
        return ("ao_vivo", rotulo, "#16A34A")

    if p in {"2t", "segundo_tempo", "2h"}:
        if min_num is not None and min_num > 90:
            return ("ao_vivo", "Acréscimos 2ºT", "#16A34A")
        rotulo = "Acréscimos 2ºT" if tem_acrescimo else "2º Tempo"
        return ("ao_vivo", rotulo, "#16A34A")

    if min_num is not None:
        if min_num <= 45:
            rotulo = "Acréscimos 1ºT" if tem_acrescimo else "1º Tempo"
            return ("ao_vivo", rotulo, "#16A34A")
        rotulo = "Acréscimos 2ºT" if tem_acrescimo else "2º Tempo"
        return ("ao_vivo", rotulo, "#16A34A")

    if p in {"acrescimos", "stoppage"}:
        return ("ao_vivo", "Nos acréscimos", "#16A34A")

    return ("ao_vivo", "Em andamento", "#16A34A")


def _normalizar_gol(gol: Dict[str, Any], mandante: str, visitante: str) -> Dict[str, Any]:
    jogador = (
        gol.get("jogador")
        or gol.get("autor")
        or gol.get("player")
        or gol.get("scorer")
        or ""
    )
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
    jogador = (
        cartao.get("jogador")
        or cartao.get("autor")
        or cartao.get("player")
        or ""
    )
    return {
        "jogador": jogador,
        "time": cartao.get("time") or cartao.get("clube") or cartao.get("team") or "",
        "minuto": cartao.get("minuto") or cartao.get("minute"),
        "cor": cor,
    }


def _mapear_evento_espn(ev: Dict[str, Any], fallback_base: Dict[str, Any]) -> Dict[str, Any]:
    competitions = ev.get("competitions") or []
    comp = competitions[0] if competitions else {}
    competitors = comp.get("competitors") or []

    home = next((c for c in competitors if c.get("homeAway") == "home"), competitors[0] if competitors else {})
    away = next((c for c in competitors if c.get("homeAway") == "away"), competitors[1] if len(competitors) > 1 else {})

    home_team = home.get("team") or {}
    away_team = away.get("team") or {}
    mandante = home_team.get("shortDisplayName") or home_team.get("displayName") or fallback_base["mandante"]
    visitante = away_team.get("shortDisplayName") or away_team.get("displayName") or fallback_base["visitante"]

    status_obj = comp.get("status") or ev.get("status") or {}
    status_type = status_obj.get("type") or {}
    state_espn = (status_type.get("state") or "").lower()
    name_espn = (status_type.get("name") or "").lower()
    completed_espn = bool(status_type.get("completed"))

    periodo_num = status_obj.get("period")
    relogio = status_obj.get("displayClock")
    minuto_num, _, _ = _extrair_minuto_base(relogio)

    if completed_espn or name_espn in STATUS_ENCERRADOS_FONTE:
        status_raw = "encerrado"
        encerrado = True
    elif name_espn == "status_halftime":
        status_raw = "intervalo"
        encerrado = False
    elif state_espn == "in":
        if periodo_num == 1:
            status_raw = "1t"
        elif periodo_num == 2:
            status_raw = "2t"
        else:
            status_raw = "ao_vivo"
        encerrado = False
    else:
        status_raw = "agendado"
        encerrado = False

    placar_m = int(home["score"]) if str(home.get("score", "")).isdigit() else None
    placar_v = int(away["score"]) if str(away.get("score", "")).isdigit() else None

    gols: List[Dict[str, Any]] = []
    amarelos: List[Dict[str, Any]] = []
    vermelhos: List[Dict[str, Any]] = []

    team_map = {
        str(home_team.get("id")): mandante,
        str(away_team.get("id")): visitante,
    }

    for det in comp.get("details") or []:
        tipo_txt = ((det.get("type") or {}).get("text") or "").lower()
        clock_txt = (det.get("clock") or {}).get("displayValue")
        athletes = det.get("athletesInvolved") or []
        jogador = (athletes[0].get("displayName") if athletes else "") or ""
        team_id = str(((det.get("team") or {}).get("id")) or "")
        clube = team_map.get(team_id, "")
        lado = "mandante" if team_id == str(home_team.get("id")) else ("visitante" if team_id == str(away_team.get("id")) else None)

        if det.get("scoringPlay") or "goal" in tipo_txt or "gol" in tipo_txt:
            es_contra = "own" in tipo_txt or "contra" in tipo_txt
            gols.append({
                "jogador": jogador,
                "time": clube,
                "lado": lado,
                "minuto": clock_txt,
                "periodo": "tempo_normal",
                "tipo": "contra" if es_contra else "normal",
            })
        elif "yellow" in tipo_txt or "amarelo" in tipo_txt:
            amarelos.append({"jogador": jogador, "time": clube, "minuto": clock_txt})
        elif "red" in tipo_txt or "vermelho" in tipo_txt:
            vermelhos.append({"jogador": jogador, "time": clube, "minuto": clock_txt})

    if (placar_m is None or placar_v is None) and gols and status_raw != "agendado":
        calc_m = 0
        calc_v = 0
        for g in gols:
            lado = g.get("lado")
            contra = g.get("tipo") == "contra"
            if lado == "mandante":
                calc_v += 1 if contra else 0
                calc_m += 0 if contra else 1
            elif lado == "visitante":
                calc_m += 1 if contra else 0
                calc_v += 0 if contra else 1
        placar_m = calc_m
        placar_v = calc_v

    data_iso = ev.get("date") or fallback_base["data_hora"]
    dt_brt = _parse_iso_brt(data_iso)
    data_texto = dt_brt.strftime("%d/%m/%Y - %H:%M") if dt_brt else fallback_base["data_texto"]
    periodo_mapa = {1: "1t", 2: "2t"}

    vencedor: Optional[str] = None
    if placar_m is not None and placar_v is not None and placar_m != placar_v:
        vencedor = "mandante" if placar_m > placar_v else "visitante"

    escudo_m = _obter_escudo(mandante, home_team.get("logo"))
    escudo_v = _obter_escudo(visitante, away_team.get("logo"))

    return {
        "id": ev.get("id") or fallback_base["id"],
        "name": f"{mandante} vs {visitante}",
        "competicao": "Campeonato Brasileiro Série A",
        "fase": "Pontos Corridos",
        "status_fase": "confirmada" if dt_brt else "horario_a_confirmar",
        "rodada": "10ª Rodada",
        "janela_rodada": "10, 11 e 12/4/2027",
        "permite_prorrogacao": False,
        "permite_penaltis": False,
        "data_hora": data_iso,
        "data_texto": data_texto,
        "estadio": _obter_estadio_mandante(mandante, fallback_base["estadio"]),
        "mandante": mandante,
        "visitante": visitante,
        "escudo_mandante": escudo_m,
        "escudo_visitante": escudo_v,
        "home_logo": escudo_m,
        "away_logo": escudo_v,
        "placar_mandante": placar_m,
        "placar_visitante": placar_v,
        "placar": f"{placar_m} - {placar_v}" if (placar_m is not None and placar_v is not None) else "vs",
        "vencedor": vencedor,
        "minuto": minuto_num if minuto_num is not None else relogio,
        "periodo": periodo_mapa.get(periodo_num),
        "status": status_raw,
        "encerrado": encerrado,
        "teve_prorrogacao": False,
        "foi_para_penaltis": False,
        "gols": gols,
        "cartoes_amarelos": amarelos,
        "cartoes_vermelhos": vermelhos,
        "penaltis": None,
    }


class SportsService:
    POLLING_SEGUNDOS = 30
    _cache_jogos: List[Dict[str, Any]] = []
    _polling_task: Optional[asyncio.Task] = None

    @classmethod
    def _buscar_espn(cls) -> List[Dict[str, Any]]:
        resultados: List[Dict[str, Any]] = []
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

            events = payload.get("events") or []
            for ev in events:
                titulo = (ev.get("name") or "").lower()
                for base in JOGOS_BRASILEIRAO_2027_R10:
                    m_norm = _normalizar_clube(base["mandante"])
                    v_norm = _normalizar_clube(base["visitante"])
                    if m_norm in titulo and v_norm in titulo:
                        resultados.append(_mapear_evento_espn(ev, base))
                        break
            if resultados:
                break
        return resultados

    @classmethod
    def buscar_fonte_externa(cls) -> List[Dict[str, Any]]:
        jogos_espn = cls._buscar_espn()
        if jogos_espn:
            return jogos_espn
        if cls._cache_jogos:
            return [dict(item) for item in cls._cache_jogos]
        return [dict(item) for item in JOGOS_BRASILEIRAO_2027_R10]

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

        gols_raw = item.get("gols") or []
        gols = [_normalizar_gol(g, mandante, visitante) for g in gols_raw if isinstance(g, dict)]

        amarelos_raw = item.get("cartoes_amarelos") or []
        vermelhos_raw = item.get("cartoes_vermelhos") or []
        amarelos = [_normalizar_cartao(c, "amarelo") for c in amarelos_raw if isinstance(c, dict)]
        vermelhos = [_normalizar_cartao(c, "vermelho") for c in vermelhos_raw if isinstance(c, dict)]

        status_raw = (item.get("status") or "agendado").strip().lower()
        encerrado_fonte = bool(item.get("encerrado")) or (status_raw in STATUS_ENCERRADOS_FONTE)
        inicio = _parse_iso_brt(item.get("data_hora"))

        if encerrado_fonte:
            status_final = "encerrado"
            tempo_jogo = item.get("tempo_jogo") or "Encerrado"
            cor_hex = "#64748B"
        elif status_raw in {"intervalo", "ht"}:
            status_final = "ao_vivo"
            tempo_jogo = "Intervalo em descanso"
            cor_hex = "#EAB308"
        elif (
            status_raw in {
                "ao_vivo",
                "live",
                "em_andamento",
                "1t",
                "primeiro_tempo",
                "1h",
                "2t",
                "segundo_tempo",
                "2h",
                "acrescimos",
                "stoppage",
            }
            or item.get("minuto") is not None
            or (inicio is not None and now >= (inicio - timedelta(minutes=10)))
        ):
            status_final, tempo_jogo, cor_hex = _classificar_por_minuto_e_periodo(
                minuto=item.get("minuto"),
                periodo=item.get("periodo"),
                status_raw=status_raw,
            )
            if item.get("tempo_jogo") and status_raw not in {"agendado", "live", "ao_vivo"}:
                tempo_jogo = item["tempo_jogo"]
        else:
            status_final = "agendado"
            tempo_jogo = "Agendado"
            cor_hex = "#38BDF8"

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
                "artilheiros_gols": [
                    {
                        "jogador": g["jogador"],
                        "time": g["time"],
                        "minuto": g["minuto"],
                        "periodo": g["periodo"],
                    }
                    for g in gols
                    if g.get("jogador")
                ],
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
    def obter_brasileirao_2027(cls, aba: Optional[str] = None) -> Dict[str, Any]:
        jogos_brutos = cls._obter_jogos_sincronos()
        jogos = [cls.enriquecer_jogo(j) for j in jogos_brutos]

        aba_norm = (aba or "").strip().lower()
        if aba_norm in {"agendado", "ao_vivo", "encerrado"}:
            filtrados = [j for j in jogos if j["status"] == aba_norm]
        else:
            filtrados = jogos

        return {
            "competicao": "Campeonato Brasileiro Série A",
            "slug": "brasileirao",
            "rodada": "10ª Rodada",
            "janela_rodada": "10, 11 e 12/4/2027",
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


def obter_jogos_serie_a(aba: Optional[str] = None) -> Dict[str, Any]:
    return SportsService.obter_brasileirao_2027(aba=aba)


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

"""Análise descritiva gestacional e gráficos para integração com a interface.

As funções recebem registros como DataFrame do Pandas ou iterável de dicionários.
Campos opcionais esperados: ``registrado_em``, ``semana_gestacional``,
``horas_sono``, ``sintomas``, ``humor``, ``disposicao`` e, para gráficos
populacionais, ``id_usuario``. O módulo não executa consultas nem faz
inferências ou diagnósticos clínicos.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime, timedelta
from typing import Any

import matplotlib.dates as mdates
import pandas as pd
from matplotlib.figure import Figure


_COLUNA_DATA = "registrado_em"
_COLUNA_SEMANA = "semana_gestacional"
_COLUNA_SONO = "horas_sono"
_COLUNA_SINTOMAS = "sintomas"
_COLUNA_HUMOR = "humor"
_COLUNA_DISPOSICAO = "disposicao"

_AVISO_CRITICO = (
    "Os sinais descritos podem exigir avaliação imediata. Procure atendimento "
    "médico de urgência agora ou ligue 192 (SAMU). Este aviso não é um "
    "diagnóstico."
)
_SINAIS_CRITICOS = (
    "sangramento vaginal",
    "sangramento",
    "dor intensa",
    "dor muito forte",
    "falta de ar",
    "dificuldade para respirar",
    "reducao dos movimentos fetais",
    "diminuicao dos movimentos fetais",
    "movimentos fetais reduzidos",
    "bebê parou de mexer",
    "bebe parou de mexer",
    "nao sinto o bebe mexer",
    "nao sinto o bebê mexer",
)

# ---------------------------------------------------------------- padrão visual
# Padrão visual ÚNICO de todos os gráficos do app (telas novas, Início
# e Minha Evolução) — mesma paleta rosa do tema, mesmo tamanho de
# figura, mesma grade e mesma legenda. Reaproveita as cores que já
# existiam em graficos_farmar_baby.py (ROSA / ROSA_CLARO / CINZA).
ROSA = "#C65378"
ROSA_CLARO = "#D7658A"
ROSA_BEM_CLARO = "#E8A7BC"  # terceira fatia da rosca — rosa claro da identidade
CINZA_APOIO = "#8A99A8"  # segunda série (ex.: diastólica) — nunca azul
COR_GRADE = "#E5E7EB"
LARGURA_LINHA = 2
TAMANHO_MARCADOR = 5
FIGURA_PADRAO = (8, 4.4)


def criar_figura_padrao(titulo=None, altura=None):
    """Figure no tamanho padrão do app, com título curto centralizado.

    Título maior (17) para ser legível numa foto de projetor/monitor.
    ``altura`` permite uma figura mais alta (ex.: Evolução do peso,
    que ficava achatada); sem ela, vale a altura padrão 4.4.
    """
    figura = Figure(figsize=(8, altura if altura else FIGURA_PADRAO[1]))
    if titulo:
        figura.suptitle(titulo, fontsize=17, fontweight="bold",
                        color="#0F172A", y=0.98)
    return figura


def padronizar_eixo(eixo, titulo=None):
    """Grade leve, rótulos legíveis, sem bordas de cima/direita e com
    folga no eixo y para a linha não encostar na borda."""
    eixo.grid(True, alpha=0.3)
    eixo.tick_params(labelsize=13)
    eixo.set_xlabel(eixo.get_xlabel(), fontsize=13)
    eixo.set_ylabel(eixo.get_ylabel(), fontsize=13)
    eixo.set_title(
        titulo if titulo is not None else eixo.get_title(), fontsize=15
    )
    eixo.spines["top"].set_visible(False)
    eixo.spines["right"].set_visible(False)
    eixo.margins(y=0.12)


def legenda_padrao(eixo):
    """Legenda sempre no mesmo lugar (canto superior esquerdo)."""
    rotulos, _ = eixo.get_legend_handles_labels()
    if rotulos:
        eixo.legend(loc="upper left", fontsize=13, framealpha=0.9)


def _para_dataframe(registros: Any) -> pd.DataFrame:
    """Converte registros para DataFrame sem modificar o objeto recebido."""
    if registros is None:
        return pd.DataFrame()
    if isinstance(registros, pd.DataFrame):
        return registros.copy()
    return pd.DataFrame(list(registros))


def _normalizar_data(valor: Any) -> pd.Timestamp | None:
    if valor is None or pd.isna(valor):
        return None
    resultado = pd.to_datetime(valor, errors="coerce")
    if pd.isna(resultado):
        return None
    timestamp = pd.Timestamp(resultado)
    if timestamp.tzinfo is not None:
        timestamp = timestamp.tz_localize(None)
    return timestamp


def filtrar_registros_por_periodo(
    registros: Any,
    data_inicio: date | datetime | str | None = None,
    data_fim: date | datetime | str | None = None,
    coluna_data: str = _COLUNA_DATA,
) -> pd.DataFrame:
    """Filtra registros pelo intervalo inclusivo; sem datas, retorna todos."""
    dados = _para_dataframe(registros)
    if data_inicio is None and data_fim is None:
        return dados.reset_index(drop=True)
    if coluna_data not in dados.columns:
        return dados.iloc[0:0].reset_index(drop=True)

    datas = pd.to_datetime(dados[coluna_data], errors="coerce")
    if getattr(datas.dt, "tz", None) is not None:
        datas = datas.dt.tz_localize(None)
    mascara = datas.notna()
    inicio = _normalizar_data(data_inicio)
    fim = _normalizar_data(data_fim)
    if inicio is not None:
        mascara &= datas >= inicio
    if fim is not None:
        # Inclui o dia final completo quando o limite é uma data sem horário.
        if fim == fim.normalize():
            fim += pd.Timedelta(days=1) - pd.Timedelta(nanoseconds=1)
        mascara &= datas <= fim
    return dados.loc[mascara].reset_index(drop=True)


def _adicionar_chave_semana(dados: pd.DataFrame) -> pd.DataFrame:
    """Usa semana gestacional ou, como alternativa, a semana-calendário."""
    resultado = dados.copy()
    if _COLUNA_SEMANA in resultado.columns:
        semana = pd.to_numeric(resultado[_COLUNA_SEMANA], errors="coerce")
    elif _COLUNA_DATA in resultado.columns:
        datas = pd.to_datetime(resultado[_COLUNA_DATA], errors="coerce")
        semana = datas.dt.to_period("W").dt.start_time
    else:
        semana = pd.Series(pd.NA, index=resultado.index)
    resultado["_semana_analise"] = semana
    return resultado


def _serie_media_semanal(dados: pd.DataFrame, coluna: str) -> pd.Series:
    if coluna not in dados.columns:
        return pd.Series(dtype="float64", name=coluna)
    valores = pd.to_numeric(dados[coluna], errors="coerce")
    trabalho = dados.assign(_valor=valores).dropna(
        subset=["_semana_analise", "_valor"]
    )
    if trabalho.empty:
        return pd.Series(dtype="float64", name=coluna)
    serie = trabalho.groupby("_semana_analise", sort=True)["_valor"].mean()
    serie.name = coluna
    return serie


def _resumo_semanal_categoria(dados: pd.DataFrame, coluna: str) -> pd.Series:
    if coluna not in dados.columns:
        return pd.Series(dtype="object", name=coluna)
    trabalho = dados.dropna(subset=["_semana_analise", coluna])
    if trabalho.empty:
        return pd.Series(dtype="object", name=coluna)

    numericos = pd.to_numeric(trabalho[coluna], errors="coerce")
    if numericos.notna().all():
        return trabalho.assign(_valor=numericos).groupby(
            "_semana_analise", sort=True
        )["_valor"].mean().rename(coluna)

    def moda(valores: pd.Series) -> str | None:
        frequentes = valores.astype(str).mode()
        return frequentes.iloc[0] if not frequentes.empty else None

    return trabalho.groupby("_semana_analise", sort=True)[coluna].agg(moda).rename(coluna)


def _ticks_inteiros(limite, max_ticks=6):
    """Ticks inteiros de 0 até ``limite`` (nunca além dele).

    O localizador padrão do matplotlib escolhe ticks além do limite do
    eixo (ex.: 14 com xlim 13,05; 9.0 com ylim 8,52) e o rótulo é
    desenhado fora da figura, cortado na borda. Com ticks explícitos
    dentro do limite, o rótulo do extremo sempre cabe.
    """
    try:
        limite = float(limite)
    except (TypeError, ValueError):
        return [0]
    if limite <= 0:
        return [0]
    passo = 1
    for candidato in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000):
        passo = candidato
        if limite / passo <= max_ticks:
            break
    return list(range(0, int(limite) + 1, passo))


def _separar_sintomas(valor: Any) -> list[str]:
    if valor is None or (not isinstance(valor, (list, tuple, set)) and pd.isna(valor)):
        return []
    itens = valor if isinstance(valor, (list, tuple, set)) else re.split(r"[,;|\n]+", str(valor))
    return [str(item).strip() for item in itens if str(item).strip()]


def _frequencia_sintomas(dados: pd.DataFrame) -> pd.Series:
    if _COLUNA_SINTOMAS not in dados.columns:
        return pd.Series(dtype="int64", name="frequencia")
    sintomas = [
        sintoma
        for valor in dados[_COLUNA_SINTOMAS]
        for sintoma in _separar_sintomas(valor)
    ]
    if not sintomas:
        return pd.Series(dtype="int64", name="frequencia")
    return pd.Series(sintomas, dtype="string").value_counts().rename("frequencia")


def calcular_metricas_gestante(
    registros: Any,
    data_inicio: date | datetime | str | None = None,
    data_fim: date | datetime | str | None = None,
) -> dict[str, Any]:
    """Calcula médias semanais de sono, sintomas e evolução descritiva.

    Para a média semanal, usa ``semana_gestacional`` quando disponível; caso
    contrário, agrupa pela semana-calendário derivada de ``registrado_em``.
    Humor/disposição numéricos são resumidos pela média e categorias pela moda.
    """
    filtrados = filtrar_registros_por_periodo(registros, data_inicio, data_fim)
    dados = _adicionar_chave_semana(filtrados)
    sono = _serie_media_semanal(dados, _COLUNA_SONO)
    sintomas = _frequencia_sintomas(filtrados)
    humor = _resumo_semanal_categoria(dados, _COLUNA_HUMOR)
    disposicao = _resumo_semanal_categoria(dados, _COLUNA_DISPOSICAO)
    evolucao = pd.concat(
        (humor.rename("humor"), disposicao.rename("disposicao")),
        axis=1,
    ).sort_index()
    evolucao.index.name = "semana"
    return {
        "media_semanal_sono": sono,
        "frequencia_sintomas": sintomas,
        "evolucao_humor_disposicao": evolucao,
        "registros_analisados": filtrados,
    }


def gerar_insights_textuais(
    metricas: dict[str, Any],
    consultas: Any = None,
    hoje: date | datetime | None = None,
    limite_sono_horas: float = 7.0,
    limite_baixa_disposicao: float = 2.0,
    minimo_repeticoes_sintoma: int = 3,
) -> list[str]:
    """Gera lembretes educativos por regras, sem diagnóstico ou causalidade."""
    insights: list[str] = []
    sono = metricas.get("media_semanal_sono", pd.Series(dtype="float64"))
    evolucao = metricas.get("evolucao_humor_disposicao", pd.DataFrame())
    sintomas = metricas.get("frequencia_sintomas", pd.Series(dtype="int64"))

    if isinstance(sono, pd.Series) and not sono.empty:
        serie_sono = sono.dropna()
        # Um texto só e coerente sobre o sono, em vez de dois lado a lado
        # que soavam contraditórios ("média recente abaixo de 7 horas" e
        # "a média aumentou"). A tendência geral compara a primeira com
        # a última média semanal; se a média recente está abaixo de 7
        # horas, isso entra no mesmo texto, como ressalva.
        mensagem_sono = None
        if not serie_sono.empty and float(serie_sono.iloc[-1]) < limite_sono_horas:
            mensagem_sono = (
                "A média recente de sono ficou abaixo de "
                f"{limite_sono_horas:g} horas."
            )
        if len(serie_sono) >= 2:
            primeira = float(serie_sono.iloc[0])
            ultima = float(serie_sono.iloc[-1])
            # Números junto com a tendência, para a ressalva ("abaixo
            # de 7 horas") não soar contraditória: subiu, mas ainda
            # está abaixo de 7.
            fmt = lambda valor: f"{valor:.1f}".replace(".", ",")
            if ultima < primeira:
                tendencia = (
                    "A média de sono diminuiu entre as semanas "
                    f"analisadas (de {fmt(primeira)} para {fmt(ultima)} "
                    "horas por noite)."
                )
            elif ultima > primeira:
                tendencia = (
                    "A média de sono aumentou entre as semanas "
                    f"analisadas (de {fmt(primeira)} para {fmt(ultima)} "
                    "horas por noite)."
                )
            else:
                tendencia = (
                    "A média de sono ficou estável entre as semanas "
                    f"analisadas ({fmt(primeira)} horas por noite)."
                )
            if mensagem_sono is None:
                mensagem_sono = tendencia
            elif ultima > primeira:
                # Subiu no geral mas a semana recente caiu: a ressalva
                # precisa do "mesmo assim" para não soar contraditória.
                mensagem_sono = (
                    f"{tendencia} Mesmo assim, a média recente ainda "
                    f"ficou abaixo de {limite_sono_horas:g} horas."
                )
            else:
                mensagem_sono = f"{tendencia} {mensagem_sono}"
            if (
                isinstance(evolucao, pd.DataFrame)
                and "disposicao" in evolucao.columns
                and len(evolucao) >= 2
            ):
                disposicao = pd.to_numeric(evolucao["disposicao"], errors="coerce").dropna().tail(2)
                if len(disposicao) == 2 and disposicao.iloc[-1] < limite_baixa_disposicao:
                    mensagem_sono += (
                        " Também há um registro recente de disposição mais baixa; "
                        "isso não quer dizer que uma coisa causa a outra."
                    )
            insights.append(mensagem_sono + " Observe como se sente e, se necessário, converse com sua equipe.")
        elif mensagem_sono is not None:
            insights.append(
                mensagem_sono + " Se isso preocupa você, converse "
                "com sua equipe de pré-natal."
            )

    if isinstance(sintomas, pd.Series) and not sintomas.empty:
        recorrentes = sintomas[sintomas >= minimo_repeticoes_sintoma].sort_values(ascending=False)
        if not recorrentes.empty:
            nomes = ", ".join(str(nome) for nome in recorrentes.index[:3])
            insights.append(
                f"Você registrou repetidamente: {nomes}. Se persistirem ou "
                "causarem preocupação, compartilhe esses registros com sua equipe de pré-natal."
            )

    data_atual = hoje.date() if isinstance(hoje, datetime) else (hoje or date.today())
    if consultas is not None:
        proximas = []
        for consulta in _para_dataframe(consultas).to_dict("records"):
            valor = consulta.get("data_consulta", consulta.get("data"))
            data_consulta = _normalizar_data(valor)
            if data_consulta is not None and data_atual <= data_consulta.date() <= data_atual + timedelta(days=7):
                proximas.append(data_consulta.date())
        if proximas:
            data_proxima = min(proximas)
            insights.append(
                "Lembrete: há uma consulta próxima em "
                f"{data_proxima.strftime('%d/%m/%Y')}. Confira o horário e o local com sua equipe."
            )

    if not insights:
        insights.append(
            "Continue registrando suas observações. Esses resumos são informativos "
            "e não substituem a avaliação da sua equipe de saúde."
        )
    return insights


def verificar_alerta_critico(texto_ou_sintomas: Any) -> str | None:
    """Retorna orientação urgente se o texto citar sinal de gravidade conhecido."""
    if texto_ou_sintomas is None:
        return None
    if isinstance(texto_ou_sintomas, (list, tuple, set)):
        texto = " ".join(str(item) for item in texto_ou_sintomas)
    else:
        texto = str(texto_ou_sintomas)
    normalizado = unicodedata.normalize("NFKD", texto.casefold())
    normalizado = "".join(char for char in normalizado if not unicodedata.combining(char))
    normalizado = re.sub(r"\s+", " ", normalizado)
    if any(sinal in normalizado for sinal in _SINAIS_CRITICOS):
        return _AVISO_CRITICO
    return None


def grafico_evolucao_semanal_sono(registros: Any) -> Figure:
    """Cria uma Figure de linha com a média semanal de horas de sono."""
    metricas = calcular_metricas_gestante(registros)
    sono = metricas["media_semanal_sono"]
    figura = criar_figura_padrao()
    eixo = figura.subplots()
    if sono.empty:
        eixo.text(0.5, 0.5, "Sem registros de sono", ha="center", va="center", transform=eixo.transAxes)
    else:
        eixo.plot(sono.index.astype(str), sono.values, marker="o",
                  color=ROSA_CLARO, linewidth=LARGURA_LINHA,
                  markersize=TAMANHO_MARCADOR)
        eixo.set_xlabel("Semana gestacional")
        eixo.set_ylabel("Média de horas")
    padronizar_eixo(eixo, "Evolução semanal do sono")
    if not sono.empty:
        # Limites "redondos" com folga: o localizador padrão escolhia o
        # tick 9.0 acima do topo do eixo e o rótulo cortava na borda.
        topo = int(float(sono.values.max())) + 2
        base = max(0, int(float(sono.values.min())) - 1)
        eixo.set_ylim(base, topo)
        eixo.set_yticks(_ticks_inteiros(topo))
    figura.tight_layout()
    return figura


def grafico_sintomas_mais_frequentes(registros: Any, limite: int = 8) -> Figure:
    """Cria uma Figure de barras com os sintomas mais registrados.

    Barras na cor da identidade do app e, no fim de cada barra, o total
    e a % dos registros com o sintoma.
    """
    if isinstance(limite, bool) or not isinstance(limite, int) or limite < 1:
        raise ValueError("limite deve ser um inteiro positivo.")
    metricas = calcular_metricas_gestante(registros)
    sintomas = metricas["frequencia_sintomas"].head(limite)
    total_registros = len(metricas.get("registros_analisados", []))
    figura = criar_figura_padrao()
    eixo = figura.subplots()
    if sintomas.empty:
        eixo.text(0.5, 0.5, "Sem sintomas registrados", ha="center", va="center", transform=eixo.transAxes)
    else:
        ordenados = sintomas.sort_values()
        ordenados.plot.barh(ax=eixo, color=ROSA)
        eixo.set_xlabel("Frequência dos registros")
        eixo.set_ylabel("")
        for i, valor in enumerate(ordenados.values):
            rotulo = f"{int(valor)}"
            if total_registros > 0:
                rotulo += f" • {round(100 * int(valor) / total_registros)}%"
            eixo.text(int(valor) + 0.1, i, rotulo, va="center", fontsize=13)
        eixo.set_xlim(0, max(ordenados.values) * 1.45 if len(ordenados) else 1)
        # Ticks inteiros dentro do limite: o localizador padrão escolhia
        # o 14 com xlim 13,05 e o rótulo cortava à direita.
        eixo.set_xticks(
            _ticks_inteiros(max(ordenados.values) * 1.45 if len(ordenados) else 1)
        )
    padronizar_eixo(eixo, "Sintomas mais registrados")
    figura.tight_layout()
    return figura


def _trimestre_da_linha(linha: pd.Series) -> str | None:
    valor = linha.get("trimestre")
    if valor is not None and not pd.isna(valor):
        texto = str(valor).strip().casefold()
        correspondencia = re.search(r"[123]", texto)
        if correspondencia:
            return f"{correspondencia.group(0)}º trimestre"
    semana = pd.to_numeric(linha.get(_COLUNA_SEMANA), errors="coerce")
    if pd.isna(semana) or not 1 <= semana <= 42:
        return None
    return "1º trimestre" if semana <= 13 else "2º trimestre" if semana <= 27 else "3º trimestre"


def grafico_distribuicao_por_trimestre(gestantes: Any) -> Figure:
    """Cria uma Figure de rosca com gestantes por trimestre.

    Se houver várias linhas por gestante identificada, usa o registro mais
    recente por ``registrado_em``; sem identificador, cada linha representa
    uma gestante.
    """
    dados = _para_dataframe(gestantes)
    if "id_usuario" in dados.columns:
        if _COLUNA_DATA in dados.columns:
            dados[_COLUNA_DATA] = pd.to_datetime(dados[_COLUNA_DATA], errors="coerce")
            dados = datos_ordenados = dados.sort_values(_COLUNA_DATA, na_position="first")
            dados = datos_ordenados.drop_duplicates("id_usuario", keep="last")
        else:
            dados = dados.drop_duplicates("id_usuario", keep="last")
    trimestres = [
        trimestre
        for _, linha in dados.iterrows()
        if (trimestre := _trimestre_da_linha(linha)) is not None
    ]
    contagens = pd.Series(trimestres, dtype="string").value_counts().reindex(
        ["1º trimestre", "2º trimestre", "3º trimestre"], fill_value=0
    )
    figura = Figure(figsize=(6, 5.4))
    eixo = figura.subplots()
    valores = contagens[contagens > 0]
    if valores.empty:
        eixo.text(0.5, 0.5, "Sem dados de trimestre", ha="center", va="center", transform=eixo.transAxes)
    else:
        # Três tons de rosa da identidade (antes a 3ª fatia era cinza).
        cores = [ROSA, ROSA_CLARO, ROSA_BEM_CLARO][: len(valores)]
        total = float(valores.sum())

        def _rotulo_pct(pct):
            # Fatia pequena demais para o número caber dentro: sem
            # rótulo interno — a % vai junto ao nome, fora da rosca.
            return "" if pct < 8 else f"{pct:.0f}%"

        rotulos = []
        for nome, valor in valores.items():
            pct = 100.0 * valor / total
            rotulos.append(
                f"{nome} ({pct:.0f}%)" if pct < 8 else nome
            )
        _, textos, autotextos = eixo.pie(
            valores.values,
            labels=rotulos,
            autopct=_rotulo_pct,
            # Centro da faixa da rosca (anel de 0,58 a 1,0): antes o
            # padrão 0,6 deixava o % na borda interna do anel,
            # parecendo deslocado da fatia.
            pctdistance=0.79,
            startangle=90,
            colors=cores,
            wedgeprops={"width": 0.42, "edgecolor": "white"},
        )
        for texto in list(textos) + list(autotextos):
            texto.set_fontsize(13)
        for autotexto in autotextos:
            autotexto.set_fontweight("bold")
        eixo.axis("equal")
    # Título como suptitle com reserva no topo (mesmo padrão dos outros
    # gráficos): o set_title do eixo deixava "Gestantes por trimestre"
    # cortado na borda de cima do card no Painel Coletivo.
    figura.suptitle("Gestantes por trimestre", fontsize=17, fontweight="bold",
                    color="#0F172A", y=0.98)
    figura.tight_layout(rect=[0, 0, 1, 0.90])
    return figura


# Alias de nome curto para consumidores existentes ou futuros.
grafico_gestantes_por_trimestre = grafico_distribuicao_por_trimestre

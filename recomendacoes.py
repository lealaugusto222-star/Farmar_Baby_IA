"""Recomendações baseadas nos dados do diário — Farmar Baby.

Diferencial do projeto (orientação do professor, 10/12): o sistema
analisa os registros do banco e devolve uma recomendação útil para a
gestante e para o profissional — por exemplo, "neste período a
gestante costuma ter mais náuseas, converse com o profissional de
saúde". Este módulo faz só a análise:

- agrega os sintomas do diário (diario_gestacional + registro_sintomas
  + sintomas) por semana gestacional e por frequência;
- escolhe o sintoma mais frequente do período, com desempate
  determinístico (menor primeira semana, depois a ordem do catálogo);
- devolve um texto de orientação GENÉRICO.

Regras de segurança (não negociáveis):
- NUNCA prescreve medicação, dose ou diagnóstico. Todo texto termina
  em "converse com seu profissional de saúde" e a tela mantém o aviso
  de que o conteúdo não substitui orientação médica.
- NUNCA inventa sintoma ou frequência: sem registros suficientes
  (menos de 3 registros com sintoma), o resultado é "sem dados",
  e a tela mostra "Sem registros suficientes para recomendar".
- A fonte é sempre declarada: "banco" (registros reais lidos via
  RepositorioEngajamento) ou "demonstracao" (dados fixos, mesmo
  padrão que o seed popular_banco_demo.py cria). Sem banco ou sem
  registros, cai para demonstração — nunca para um erro na tela.

Este módulo não importa Tkinter: a agregação é pura e testável sem
janela. A leitura do banco é preguiçosa (import dentro da função),
para a tela continuar abrindo mesmo sem MySQL.
"""

from collections import Counter

# Mínimo de registros com sintoma para uma recomendação existir.
MINIMO_REGISTROS = 3

# Catálogo de sintomas, na mesma ordem do seed (popular_banco_demo.py).
SINTOMAS_CATALOGO = [
    "Náuseas", "Cansaço", "Dor nas costas", "Insônia",
    "Azia", "Inchaço", "Ansiedade",
]
_ORDEM_CATALOGO = {nome: i for i, nome in enumerate(SINTOMAS_CATALOGO)}

# Orientações genéricas por sintoma: só contexto e o encaminhamento
# ao profissional. Nenhuma delas sugere remédio, dose ou diagnóstico.
ORIENTACOES_GENERICAS = {
    "Náuseas": (
        "Enjoos são um dos sintomas mais comuns da gestação. "
        "Converse com seu profissional de saúde sobre a frequência e "
        "a intensidade — ele avalia se é preciso ajustar a alimentação, "
        "a rotina ou o acompanhamento."
    ),
    "Cansaço": (
        "Cansaço frequente merece atenção ao sono e à rotina. Converse "
        "com seu profissional de saúde sobre como você tem dormido e "
        "se o cansaço está atrapalhando o seu dia a dia."
    ),
    "Dor nas costas": (
        "Dor nas costas aparece com frequência conforme a gestação "
        "avança. Converse com seu profissional de saúde sobre a dor — "
        "ele avalia a causa e o que pode ajudar no seu caso."
    ),
    "Insônia": (
        "Dificuldade para dormir é comum na gestação e afeta o resto "
        "do dia. Converse com seu profissional de saúde sobre o seu "
        "sono antes de mudar qualquer hábito ou rotina."
    ),
    "Azia": (
        "Azia costuma aparecer com mais frequência no meio e no fim da "
        "gestação. Converse com seu profissional de saúde sobre quando "
        "ela aparece e o que você tem comido."
    ),
    "Inchaço": (
        "Inchaço leve é comum, mas inchaço repentino ou muito forte "
        "precisa de avaliação. Converse com seu profissional de saúde "
        "e procure atendimento se ele surgir de repente."
    ),
    "Ansiedade": (
        "Ansiedade na gestação é comum e merece acolhimento. Converse "
        "com seu profissional de saúde sobre como você tem se sentido — "
        "ele pode indicar o melhor apoio para você."
    ),
}
ORIENTACAO_PADRAO = (
    "Esse sintoma apareceu com frequência nos registros. Converse com "
    "seu profissional de saúde sobre ele — só ele pode avaliar o seu caso."
)


def _registros_demo():
    """Registros de demonstração: o mesmo padrão que o seed cria.

    popular_banco_demo.py cria 14 registros para Ana Paula Silva,
    semanas 17 a 24, com 2 sintomas por registro em ciclo de 7
    (nomes[(i + k) % 7], k em (0, 2)). Cada sintoma aparece 4 vezes;
    o desempate (menor primeira semana, depois a ordem do catálogo)
    deixa Náuseas no topo.
    """
    registros = []
    for i in range(14):
        semana = max(1, 24 - ((13 - i) * 4) // 7)
        sintomas = [
            SINTOMAS_CATALOGO[(i + k) % len(SINTOMAS_CATALOGO)]
            for k in (0, 2)
        ]
        registros.append(
            {"semana_gestacional": semana, "sintomas": sintomas}
        )
    return registros


DEMO_REGISTROS_DIARIO = _registros_demo()


def _nomes_sintomas(sintomas):
    """Normaliza a lista de sintomas de um registro para nomes."""
    nomes = []
    for item in sintomas or []:
        if isinstance(item, dict):
            nome = item.get("nome")
        else:
            nome = item
        if isinstance(nome, str) and nome.strip():
            nomes.append(nome.strip())
    return nomes


def agregar_sintomas(registros):
    """Agrega sintomas do diário por frequência e por semana.

    ``registros``: lista de dicts com ``semana_gestacional`` (int ou
    None) e ``sintomas`` (lista de nomes ou de dicts com "nome", no
    formato de ``RepositorioEngajamento.listar_registros_diario``).

    Retorna um agregado com ``total_registros`` (registros com ao
    menos um sintoma), ``semanas`` (semanas com registro, ordenadas)
    e ``por_sintoma`` (lista ordenada por total desc., desempate por
    menor primeira semana e pela ordem do catálogo).
    """
    por_sintoma = {}
    semanas_geral = set()
    total_registros = 0
    for registro in registros or []:
        nomes = _nomes_sintomas(registro.get("sintomas"))
        if not nomes:
            continue
        total_registros += 1
        semana = registro.get("semana_gestacional")
        try:
            semana = int(semana) if semana is not None else None
        except (TypeError, ValueError):
            semana = None
        if semana:
            semanas_geral.add(semana)
        for nome in dict.fromkeys(nomes):
            entrada = por_sintoma.setdefault(
                nome, {"nome": nome, "total": 0, "semanas": set()}
            )
            entrada["total"] += 1
            if semana:
                entrada["semanas"].add(semana)
    ordenados = []
    for entrada in por_sintoma.values():
        semanas = sorted(entrada["semanas"])
        ordenados.append({
            "nome": entrada["nome"],
            "total": entrada["total"],
            "semanas": semanas,
            "primeira_semana": semanas[0] if semanas else None,
            "ultima_semana": semanas[-1] if semanas else None,
        })
    ordenados.sort(key=lambda e: (
        -e["total"],
        e["primeira_semana"] if e["primeira_semana"] is not None else 99,
        _ORDEM_CATALOGO.get(e["nome"], 99),
        e["nome"],
    ))
    return {
        "total_registros": total_registros,
        "semanas": sorted(semanas_geral),
        "por_sintoma": ordenados,
        "total_gestantes": None,
    }


def agregar_resumo_profissional(linhas):
    """Agrega o resumo coletivo do profissional por sintoma.

    ``linhas``: retorno de
    ``RepositorioEngajamento.obter_resumo_gestantes_profissional``
    (uma linha por paciente/sintoma, com ``nome``, ``sintoma``,
    ``frequencia`` e ``trimestre``). O agregado tem o mesmo formato
    de :func:`agregar_sintomas`, com ``total_mencoes`` no lugar de
    registros e ``total_gestantes`` preenchido. Semanas não existem
    nessa consulta: ``semanas`` fica vazio e o período é descrito
    por trimestre.
    """
    por_sintoma = {}
    gestantes = set()
    trimestres_geral = set()
    total_mencoes = 0
    for linha in linhas or []:
        nome_paciente = (linha or {}).get("nome")
        if nome_paciente:
            gestantes.add(nome_paciente)
        sintoma = (linha or {}).get("sintoma")
        if not sintoma:
            continue
        try:
            frequencia = int((linha or {}).get("frequencia") or 0)
        except (TypeError, ValueError):
            frequencia = 0
        if frequencia <= 0:
            continue
        total_mencoes += frequencia
        trimestre = (linha or {}).get("trimestre")
        try:
            trimestre = int(trimestre) if trimestre is not None else None
        except (TypeError, ValueError):
            trimestre = None
        if trimestre:
            trimestres_geral.add(trimestre)
        entrada = por_sintoma.setdefault(
            sintoma, {"nome": sintoma, "total": 0, "trimestres": set()}
        )
        entrada["total"] += frequencia
        if trimestre:
            entrada["trimestres"].add(trimestre)
    ordenados = []
    for entrada in por_sintoma.values():
        trimestres = sorted(entrada["trimestres"])
        ordenados.append({
            "nome": entrada["nome"],
            "total": entrada["total"],
            "semanas": [],
            "trimestres": trimestres,
            "primeira_semana": None,
            "ultima_semana": None,
        })
    ordenados.sort(key=lambda e: (
        -e["total"],
        _ORDEM_CATALOGO.get(e["nome"], 99),
        e["nome"],
    ))
    return {
        "total_registros": total_mencoes,
        "total_mencoes": total_mencoes,
        "total_gestantes": len(gestantes),
        "semanas": [],
        "trimestres": sorted(trimestres_geral),
        "por_sintoma": ordenados,
    }


def recomendacao_principal(agregado):
    """Sintoma mais frequente do agregado, ou None sem dados suficientes.

    Exige ao menos MINIMO_REGISTROS registros (gestante) ou menções
    (profissional). Sem isso, a tela mostra "sem registros
    suficientes" em vez de inventar uma recomendação.
    """
    if not agregado:
        return None
    if agregado.get("total_registros", 0) < MINIMO_REGISTROS:
        return None
    por_sintoma = agregado.get("por_sintoma") or []
    return por_sintoma[0] if por_sintoma else None


def texto_orientacao_generica(sintoma):
    """Texto de orientação genérico para um sintoma (sem prescrição)."""
    return ORIENTACOES_GENERICAS.get(sintoma, ORIENTACAO_PADRAO)


def _id_usuario(usuario):
    """ID do usuário logado, ou None (convidado e login demo usam id 1)."""
    if not isinstance(usuario, dict):
        return None
    if usuario.get("convidado"):
        return None
    usuario_id = usuario.get("id")
    return usuario_id if isinstance(usuario_id, int) and usuario_id > 0 else None


def buscar_recomendacao(usuario, perfil="gestante"):
    """Busca a recomendação: banco primeiro, demonstração se não der.

    Retorna ``(agregado, fonte)`` com fonte "banco" ou "demonstracao".
    O banco só é tentado com o id real do login (``banco.validar_login``
    devolve o id_usuario); o login de demonstração/convidado usa id 1
    fixo e por isso NÃO tenta o banco — vai direto para demonstração.
    Qualquer erro de banco (sem .env, sem MySQL, tabela ausente) ou
    poucos registros também cai para demonstração, sem estourar na tela.
    """
    usuario_id = _id_usuario(usuario)
    if usuario_id is not None:
        try:
            from repositorio_engajamento import RepositorioEngajamento

            repositorio = RepositorioEngajamento()
            if perfil == "profissional":
                linhas = repositorio.obter_resumo_gestantes_profissional(
                    usuario_id
                )
                agregado = agregar_resumo_profissional(linhas)
            else:
                registros = repositorio.listar_registros_diario(usuario_id)
                agregado = agregar_sintomas(registros)
            if recomendacao_principal(agregado) is not None:
                return agregado, "banco"
        except Exception:
            pass
    return agregar_sintomas(DEMO_REGISTROS_DIARIO), "demonstracao"

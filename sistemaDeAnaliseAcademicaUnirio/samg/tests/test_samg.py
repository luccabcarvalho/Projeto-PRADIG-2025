import os
from pathlib import Path
import sys

import pandas as pd
import pytest

# Garante que o diretório raiz do projeto Django esteja no sys.path e que o Django esteja inicializado
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import django
from django.conf import settings

if not settings.configured:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sistemaDeAnaliseAcademicaUnirio.settings')
    try:
        django.setup()
    except Exception:
        # Fallback caso o ambiente virtual ativo não tenha pacotes externos opcionais (ex.: allauth)
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            BASE_DIR=PROJECT_ROOT,
            MEDIA_ROOT=str(PROJECT_ROOT / 'visualizacoes' / 'user_uploads'),
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
                'django.contrib.staticfiles',
                'visualizacoes',
            ],
            STATIC_URL='/static/',
            TEMPLATES=[{
                'BACKEND': 'django.template.backends.django.DjangoTemplates',
                'DIRS': [str(PROJECT_ROOT / 'visualizacoes' / 'templates')],
                'APP_DIRS': True,
                'OPTIONS': {
                    'context_processors': [
                        'django.template.context_processors.request',
                    ],
                },
            }],
        )
        django.setup()

from samg.frontend.common import (
    buildHistoricoConcluido,
    carregaCurriculo,
    carregaEquivalencias,
    compareCurriculos,
    extractName,
    extractSigla,
    filtrarResultadoComparacao,
    normalizeText,
    obterProximaVersao,
    statusInfo,
)


# =====================================================================
# FIXTURES: Cenários com outros cursos da UNIRIO (ex.: Ciências Biológicas /
# Biologia, Engenharia de Produção e Medicina) e diferentes tipos de disciplinas
# =====================================================================

@pytest.fixture
def curriculo_bio_2018():
    """Currículo antigo (2018/1) do curso de Ciências Biológicas - Biologia (COD CURSO 310)."""
    return pd.DataFrame([
        {
            'COD CURSO': '310',
            'NUM VERSAO': '2018/1',
            'COD DISCIPLINA': 'BIO0101',
            'NOME DISCIPLINA': 'BIO0101 - Biologia Celular e Molecular',
            'NOME LIMPO': 'Biologia Celular e Molecular',
            'NOME NORMALIZADO': normalizeText('BIO0101 - Biologia Celular e Molecular'),
            'PERIODO IDEAL_NUM': 1,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Obrigatória',
        },
        {
            'COD CURSO': '310',
            'NUM VERSAO': '2018/1',
            'COD DISCIPLINA': 'BIO0102',
            'NOME DISCIPLINA': 'BIO0102 - Zoologia de Invertebrados I',
            'NOME LIMPO': 'Zoologia de Invertebrados I',
            'NOME NORMALIZADO': normalizeText('BIO0102 - Zoologia de Invertebrados I'),
            'PERIODO IDEAL_NUM': 1,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Obrigatória',
        },
        {
            'COD CURSO': '310',
            'NUM VERSAO': '2018/1',
            'COD DISCIPLINA': 'BIO0199',
            'NOME DISCIPLINA': 'BIO0199 - Botânica Criptogâmica',
            'NOME LIMPO': 'Botânica Criptogâmica',
            'NOME NORMALIZADO': normalizeText('BIO0199 - Botânica Criptogâmica'),
            'PERIODO IDEAL_NUM': 2,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Obrigatória',
        },
        {
            'COD CURSO': '310',
            'NUM VERSAO': '2018/1',
            'COD DISCIPLINA': 'ELE0301',
            'NOME DISCIPLINA': 'ELE0301 - Tópicos em Ecologia Marinha',
            'NOME LIMPO': 'Tópicos em Ecologia Marinha',
            'NOME NORMALIZADO': normalizeText('ELE0301 - Tópicos em Ecologia Marinha'),
            'PERIODO IDEAL_NUM': 3,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Eletiva',
        },
        {
            'COD CURSO': '310',
            'NUM VERSAO': '2018/1',
            'COD DISCIPLINA': 'BIO0801',
            'NOME DISCIPLINA': 'BIO0801 - Conservação da Biodiversidade',
            'NOME LIMPO': 'Conservação da Biodiversidade',
            'NOME NORMALIZADO': normalizeText('BIO0801 - Conservação da Biodiversidade'),
            'PERIODO IDEAL_NUM': 6,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Optativa',
        },
        {
            'COD CURSO': '310',
            'NUM VERSAO': '2018/1',
            'COD DISCIPLINA': 'DCG0101',
            'NOME DISCIPLINA': 'DCG0101 - Atividade de Extensão em Educação Ambiental',
            'NOME LIMPO': 'Atividade de Extensão em Educação Ambiental',
            'NOME NORMALIZADO': normalizeText('DCG0101 - Atividade de Extensão em Educação Ambiental'),
            'PERIODO IDEAL_NUM': 7,
            'CH TOTAL': 30,
            'TIPO DISCIPLINA': 'Disciplina Complementar de Graduação',
        },
    ])


@pytest.fixture
def curriculo_bio_2024():
    """Currículo novo (2024/1) do curso de Ciências Biológicas - Biologia (COD CURSO 310)."""
    return pd.DataFrame([
        {
            # Equivalência explícita na tabela: BIO0101 -> BIO0210 (mudou código e nome)
            'COD CURSO': '310',
            'NUM VERSAO': '2024/1',
            'COD DISCIPLINA': 'BIO0210',
            'NOME DISCIPLINA': 'BIO0210 - Fundamentos de Biologia Celular',
            'NOME LIMPO': 'Fundamentos de Biologia Celular',
            'NOME NORMALIZADO': normalizeText('BIO0210 - Fundamentos de Biologia Celular'),
            'PERIODO IDEAL_NUM': 1,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Obrigatória',
        },
        {
            # Equivalência por nome normalizado (fallback): BIO0102 -> BIO0202
            'COD CURSO': '310',
            'NUM VERSAO': '2024/1',
            'COD DISCIPLINA': 'BIO0202',
            'NOME DISCIPLINA': 'BIO0202 - ZOOLOGIA DE INVERTEBRADOS I',
            'NOME LIMPO': 'ZOOLOGIA DE INVERTEBRADOS I',
            'NOME NORMALIZADO': normalizeText('BIO0202 - ZOOLOGIA DE INVERTEBRADOS I'),
            'PERIODO IDEAL_NUM': 1,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Obrigatória',
        },
        {
            # Disciplina nova exclusiva do currículo 2024/1
            'COD CURSO': '310',
            'NUM VERSAO': '2024/1',
            'COD DISCIPLINA': 'BIO0305',
            'NOME DISCIPLINA': 'BIO0305 - Bioinformática e Genômica',
            'NOME LIMPO': 'Bioinformática e Genômica',
            'NOME NORMALIZADO': normalizeText('BIO0305 - Bioinformática e Genômica'),
            'PERIODO IDEAL_NUM': 4,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Obrigatória',
        },
        {
            'COD CURSO': '310',
            'NUM VERSAO': '2024/1',
            'COD DISCIPLINA': 'ELE0401',
            'NOME DISCIPLINA': 'ELE0401 - Tópicos em Ecologia Marinha',
            'NOME LIMPO': 'Tópicos em Ecologia Marinha',
            'NOME NORMALIZADO': normalizeText('ELE0401 - Tópicos em Ecologia Marinha'),
            'PERIODO IDEAL_NUM': 3,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Eletiva',
        },
        {
            'COD CURSO': '310',
            'NUM VERSAO': '2024/1',
            'COD DISCIPLINA': 'BIO0901',
            'NOME DISCIPLINA': 'BIO0901 - Conservação da Biodiversidade',
            'NOME LIMPO': 'Conservação da Biodiversidade',
            'NOME NORMALIZADO': normalizeText('BIO0901 - Conservação da Biodiversidade'),
            'PERIODO IDEAL_NUM': 6,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Optativa',
        },
    ])


@pytest.fixture
def tabela_equivalencias_bio():
    """Tabela de equivalências explícitas para o currículo 2024/1 de Biologia."""
    return pd.DataFrame([
        {
            'COD_ANTIGO': 'BIO0101',
            'COD_NOVO': 'BIO0210',
            'NUM_VERSAO': '2024/1',
        }
    ])


# =====================================================================
# TESTES UNITÁRIOS E FUNCIONAIS COM PYTEST
# =====================================================================

@pytest.mark.parametrize(
    "entrada,sigla_esperada,nome_esperado,norm_esperado",
    [
        (
            "BIO0101 - Biologia Celular e Molecular",
            "BIO0101",
            "Biologia Celular e Molecular",
            "biologia celular e molecular",
        ),
        (
            "EPR0204 - Pesquisa Operacional I",
            "EPR0204",
            "Pesquisa Operacional I",
            "pesquisa operacional i",
        ),
        (
            "MAT0102 - Álgebra Linear & Geometria Analítica",
            "MAT0102",
            "Álgebra Linear & Geometria Analítica",
            "algebra linear geometria analitica",
        ),
    ],
    ids=[
        "Biologia (BIO0101)",
        "Eng. Producao (EPR0204)",
        "Matematica (MAT0102)",
    ],
)
def test_extracao_e_normalizacao_disciplinas_outros_cursos(
    entrada, sigla_esperada, nome_esperado, norm_esperado
):
    """Valida extração de código, nome limpo e normalização textual para diferentes cursos da UNIRIO."""
    sigla = extractSigla(entrada)
    nome = extractName(entrada)
    norm = normalizeText(entrada)
    print(f"\n    [Entrada] '{entrada}'")
    print(f"    [Saída]   sigla='{sigla}' | nome='{nome}' | normalizado='{norm}'")
    assert sigla == sigla_esperada
    assert nome == nome_esperado
    assert norm == norm_esperado


@pytest.mark.parametrize(
    "status_raw,label_esperado,badge_esperado,concluida",
    [
        ("APV- Aprovado", "Concluída", "success", True),
        ("ADI - Aproveitamento de créditos da disciplina", "Concluída", "success", True),
        ("DIS - Dispensa sem nota", "Concluída", "success", True),
        ("ASC - Matrícula", "Cursando", "info", False),
        ("REP - Reprovado por nota/conceito", "Não concluída", "danger", False),
        ("REF - Reprovado por falta", "Não concluída", "danger", False),
        ("", "Não cursada", "light", False),
    ],
    ids=[
        "APV -> Concluida",
        "ADI -> Concluida",
        "DIS -> Concluida",
        "ASC -> Cursando",
        "REP -> Nao concluida",
        "REF -> Nao concluida",
        "Vazio -> Nao cursada",
    ],
)
def test_classificacao_status_historico(status_raw, label_esperado, badge_esperado, concluida):
    """Garante a classificação correta de aprovações, dispensas, matrículas e reprovações."""
    label, badge, is_concl, _, _ = statusInfo(status_raw)
    print(f"\n    [Entrada] status='{status_raw or '(vazio)'}'")
    print(f"    [Saída]   label='{label}' | badge='{badge}' | concluida={is_concl}")
    assert label == label_esperado
    assert badge == badge_esperado
    assert is_concl is concluida


def test_historico_multiplas_tentativas_considera_ultimo_lancamento():
    """Aluno reprovado em 2022.1 e aprovado em 2022.2 deve constar como concluído."""
    df_historico = pd.DataFrame([
        {
            'MATR ALUNO': '2022310001',
            'COD ATIV CURRIC': 'BIO0101',
            'ANO_NUM': 2022,
            'PERIODO_NUM': 1,
            'SITUACAO_ITEM_NUM': 2,
            'DESCR SITUACAO': 'REP - Reprovado por nota/conceito',
        },
        {
            'MATR ALUNO': '2022310001',
            'COD ATIV CURRIC': 'BIO0101',
            'ANO_NUM': 2022,
            'PERIODO_NUM': 2,
            'SITUACAO_ITEM_NUM': 1,
            'DESCR SITUACAO': 'APV- Aprovado',
        },
        {
            'MATR ALUNO': '2022310001',
            'COD ATIV CURRIC': 'EPR0204',
            'ANO_NUM': 2023,
            'PERIODO_NUM': 1,
            'SITUACAO_ITEM_NUM': 1,
            'DESCR SITUACAO': 'TRA - Trancamento de disciplina',
        },
    ])

    concluidas = buildHistoricoConcluido(df_historico, '2022310001')
    print("\n    [Entrada] Matrícula 2022310001 | BIO0101 (2022.1 REP -> 2022.2 APV), EPR0204 (2023.1 TRA)")
    print(f"    [Saída]   Disciplinas concluídas={sorted(concluidas)}")
    assert 'BIO0101' in concluidas
    assert 'EPR0204' not in concluidas


def test_migracao_aluno_sem_disciplinas_cursadas_retorna_aproveitamento_zero(
    curriculo_bio_2018, curriculo_bio_2024, tabela_equivalencias_bio
):
    """Se o aluno concluiu 0 disciplinas, o aproveitamento deve ser 0.0% mesmo havendo equivalências na grade."""
    historico_vazio = set()
    resultado = compareCurriculos(
        curriculo_bio_2018,
        curriculo_bio_2024,
        historico_vazio,
        tabela_equivalencias_bio,
    )

    resumo = resultado['resumo']
    print("\n    [Entrada] Biologia (2018/1 -> 2024/1) | Histórico concluído={}")
    print(
        f"    [Saída]   reaproveitaveis_grade={resumo['reaproveitadas']} | "
        f"aproveitadas_aluno={resumo['aproveitadas_pelo_aluno']} | "
        f"aproveitamento={resumo['aproveitamento']}%"
    )
    # Existem 4 disciplinas reaproveitáveis na grade completa (2 obrigatórias + 1 eletiva + 1 optativa)
    assert resumo['reaproveitadas'] == 4
    assert resumo['aproveitadas_pelo_aluno'] == 0
    assert resumo['aproveitamento'] == 0.0
    assert len(resultado['disciplinas_reaproveitadas']) == 0


def test_migracao_calculo_aproveitamento_sobre_reaproveitaveis_possiveis(
    curriculo_bio_2018, curriculo_bio_2024, tabela_equivalencias_bio
):
    """Valida equivalência explícita + fallback por nome e cálculo de aproveitamento (Opção 2) em Biologia."""
    # Aluno concluiu BIO0101 (equivalência explícita -> BIO0210) e BIO0199 (sem equivalente)
    historico_concluido = {'BIO0101', 'BIO0199'}

    resultado = compareCurriculos(
        curriculo_bio_2018,
        curriculo_bio_2024,
        historico_concluido,
        tabela_equivalencias_bio,
    )
    filtrado_obrig = filtrarResultadoComparacao(resultado, apenas_obrigatorias=True)

    # Na grade obrigatória: BIO0101 e BIO0102 são reaproveitáveis (2 possíveis); BIO0199 não tem equivalente (1)
    obrig_items = filtrado_obrig['comparacao']
    reaproveitaveis_obrig = [item for item in obrig_items if item['reaproveitada']]
    aproveitadas_aluno_obrig = filtrado_obrig['disciplinas_reaproveitadas']
    sem_equivalente_obrig = filtrado_obrig['disciplinas_nao_reaproveitadas']

    percentual_obrig = round((len(aproveitadas_aluno_obrig) / len(reaproveitaveis_obrig)) * 100, 1)
    print(f"\n    [Entrada] Biologia (2018/1 -> 2024/1) | Concluídas={sorted(historico_concluido)}")
    print(
        f"    [Saída]   obrigatórias={len(obrig_items)} | reaproveitáveis={len(reaproveitaveis_obrig)} | "
        f"reaproveitada={aproveitadas_aluno_obrig[0]['codigo_atual']}->{aproveitadas_aluno_obrig[0]['codigo_novo']} | "
        f"sem_equiv={sem_equivalente_obrig[0]['codigo_atual']} | aproveitamento={percentual_obrig}%"
    )

    assert len(obrig_items) == 3
    assert len(reaproveitaveis_obrig) == 2
    assert len(aproveitadas_aluno_obrig) == 1
    assert aproveitadas_aluno_obrig[0]['codigo_atual'] == 'BIO0101'
    assert aproveitadas_aluno_obrig[0]['codigo_novo'] == 'BIO0210'
    assert len(sem_equivalente_obrig) == 1
    assert sem_equivalente_obrig[0]['codigo_atual'] == 'BIO0199'

    # Percentual esperado (Opção 2): 1 concluída e reaproveitada / 2 reaproveitáveis possíveis = 50.0%
    assert percentual_obrig == 50.0


@pytest.mark.parametrize(
    "apenas_pendentes,mostrar_eletivas,mostrar_optativas,mostrar_demais,codigos_esperados",
    [
        # 1. Padrão: apenas obrigatórias (concluídas + pendentes)
        (False, False, False, False, {'BIO0101', 'BIO0102', 'BIO0199'}),
        # 2. Padrão + Pendentes: apenas obrigatórias pendentes (BIO0102 e BIO0199)
        (True, False, False, False, {'BIO0102', 'BIO0199'}),
        # 3. Obrigatórias + Eletivas (concluídas + pendentes)
        (False, True, False, False, {'BIO0101', 'BIO0102', 'BIO0199', 'ELE0301'}),
        # 4. Obrigatórias + Eletivas + Pendentes (exclui BIO0101 e ELE0301 que foram concluídas)
        (True, True, False, False, {'BIO0102', 'BIO0199'}),
        # 5. Obrigatórias + Optativas + Outras + Pendentes (inclui BIO0801 e DCG0101 pendentes)
        (True, False, True, True, {'BIO0102', 'BIO0199', 'BIO0801', 'DCG0101'}),
        # 6. Todos os tipos ativos sem filtro de pendentes
        (
            False,
            True,
            True,
            True,
            {'BIO0101', 'BIO0102', 'BIO0199', 'ELE0301', 'BIO0801', 'DCG0101'},
        ),
    ],
    ids=[
        "Padrao (so obrigatorias)",
        "Obrigatorias + Pendentes",
        "Obrigatorias + Eletivas",
        "Obrigatorias + Eletivas + Pendentes",
        "Obrigatorias + Optativas + Outras + Pendentes",
        "Todos os tipos ativos",
    ],
)
def test_filtros_cumulativos_disciplinas(
    curriculo_bio_2018,
    curriculo_bio_2024,
    tabela_equivalencias_bio,
    apenas_pendentes,
    mostrar_eletivas,
    mostrar_optativas,
    mostrar_demais,
    codigos_esperados,
):
    """Garante que os filtros somam tipos às obrigatórias e filtram pendentes quando solicitado."""
    # Aluno concluiu uma obrigatória (BIO0101) e uma eletiva (ELE0301)
    historico_concluido = {'BIO0101', 'ELE0301'}
    resultado = compareCurriculos(
        curriculo_bio_2018,
        curriculo_bio_2024,
        historico_concluido,
        tabela_equivalencias_bio,
    )

    filtrado = filtrarResultadoComparacao(
        resultado,
        apenas_obrigatorias=True,
        apenas_pendentes=apenas_pendentes,
        mostrar_eletivas=mostrar_eletivas,
        mostrar_optativas=mostrar_optativas,
        mostrar_demais=mostrar_demais,
    )

    codigos_obtidos = {item['codigo_atual'] for item in filtrado['comparacao']}
    print(
        f"\n    [Filtros] pendentes={apenas_pendentes} | eletivas={mostrar_eletivas} | "
        f"optativas={mostrar_optativas} | outras={mostrar_demais}"
    )
    print(f"    [Saída]   códigos={sorted(codigos_obtidos)}")
    assert codigos_obtidos == codigos_esperados


# =====================================================================
# CENÁRIOS COM CURSOS DE MAIS DE 8 PERÍODOS (10 E 12 PERÍODOS - UNIRIO)
# Ex.: Engenharia de Produção / Direito (10 períodos) e Medicina (12 períodos)
# =====================================================================

@pytest.fixture
def curriculo_12_periodos():
    """Simula um curso da UNIRIO com 12 períodos (ex.: Medicina - COD CURSO 510)."""
    linhas = []
    for p in range(1, 13):
        codigo = f"MED{p:02d}01"
        nome = f"{codigo} - Clínica Integrada {p}"
        linhas.append({
            'COD CURSO': '510',
            'NUM VERSAO': '2020/1',
            'COD DISCIPLINA': codigo,
            'NOME DISCIPLINA': nome,
            'NOME LIMPO': extractName(nome),
            'NOME NORMALIZADO': normalizeText(nome),
            'PERIODO IDEAL': str(p),
            'PERIODO IDEAL_NUM': p,
            'CH TOTAL': 90,
            'TOTAL CH': 1080,
            'TIPO DISCIPLINA': 'Obrigatória',
        })
    # Adiciona uma optativa no 11º período para testar filtros acima do 8º período
    linhas.append({
        'COD CURSO': '510',
        'NUM VERSAO': '2020/1',
        'COD DISCIPLINA': 'MED1199',
        'NOME DISCIPLINA': 'MED1199 - Tópicos em Cirurgia Robótica',
        'NOME LIMPO': 'Tópicos em Cirurgia Robótica',
        'NOME NORMALIZADO': normalizeText('MED1199 - Tópicos em Cirurgia Robótica'),
        'PERIODO IDEAL': '11',
        'PERIODO IDEAL_NUM': 11,
        'CH TOTAL': 60,
        'TOTAL CH': 1080,
        'TIPO DISCIPLINA': 'Optativa',
    })
    return pd.DataFrame(linhas)


def test_progresso_curso_12_periodos_ordenacao_e_filtros(curriculo_12_periodos, monkeypatch):
    """Garante que cursos com > 8 períodos (ex.: 10 ou 12) renderizam todos os períodos em ordem numérica."""
    from django.http import HttpResponse
    from django.test import RequestFactory
    import samg.frontend.progresso as progresso_mod

    df_alunos_mock = pd.DataFrame([
        {
            'MATR ALUNO': '20205100001',
            'NOME PESSOA': 'Ana Beatriz Souza',
            'COD CURSO': '510',
            'NUM VERSAO': '2020/1',
        }
    ])
    # Aluna concluiu do 1º ao 9º período; 10º, 11º e 12º estão pendentes
    df_historico_mock = pd.DataFrame([
        {
            'MATR ALUNO': '20205100001',
            'COD ATIV CURRIC': f"MED{p:02d}01",
            'DESCR SITUACAO': 'APV- Aprovado',
            'ANO_NUM': 2020 + (p - 1) // 2,
            'PERIODO_NUM': 1 if p % 2 == 1 else 2,
            'PERIODO': f"{1 if p % 2 == 1 else 2}º Semestre",
            'SITUACAO_ITEM_NUM': 1,
            'TOTAL CARGA HORARIA': 90,
            'MEDIA FINAL': '8.5',
            'NUM VERSAO': '2020/1',
        }
        for p in range(1, 10)
    ])

    monkeypatch.setattr(progresso_mod, 'carregaBD', lambda: (df_alunos_mock, df_historico_mock, None))
    monkeypatch.setattr(progresso_mod, 'carregaCurriculo', lambda v: curriculo_12_periodos.copy())

    contexto_capturado = {}

    def _spy_render(request, template_name, context):
        contexto_capturado.clear()
        contexto_capturado.update(context)
        return HttpResponse('OK', status=200)

    monkeypatch.setattr(progresso_mod, 'render', _spy_render)

    rf = RequestFactory()

    class DummyUser:
        is_authenticated = True
        username = '20205100001'

    # 1) Consulta padrão (Obrigatórias do 1º ao 12º período)
    req = rf.get('/progresso/', {'matr_aluno': '20205100001'})
    req.user = DummyUser()
    req.session = {}
    resp = progresso_mod.progresso(req)
    assert resp.status_code == 200

    grade = contexto_capturado['filteredCurriculoGrade']
    periodos_numeros = [p['periodo'] for p in grade]
    periodos_labels = [p['periodo_label'] for p in grade]

    # Deve conter exatamente os 12 períodos na ordem numérica (1..12, e não 1, 10, 11, 12, 2...)
    assert periodos_numeros == list(range(1, 13))
    assert '9º período' in periodos_labels
    assert '10º período' in periodos_labels
    assert '11º período' in periodos_labels
    assert '12º período' in periodos_labels

    stats = contexto_capturado['curriculoStats']
    print(
        f"\n    [Entrada] Medicina (12 períodos, COD 510) | Concluídas: 1º ao 9º período"
    )
    print(
        f"    [Saída 1] Períodos ordenados={periodos_numeros} | "
        f"concluídas={stats['obrigatorias_concluidas']}/{stats['obrigatorias_total']} | "
        f"pendentes={stats['obrigatorias_pendentes']}"
    )
    assert stats['obrigatorias_total'] == 12
    assert stats['obrigatorias_concluidas'] == 9
    assert stats['obrigatorias_pendentes'] == 3

    # 2) Filtro de Pendentes + Optativas em curso de 12 períodos
    req_pend = rf.get('/progresso/', {
        'matr_aluno': '20205100001',
        'apenas_pendentes': '1',
        'mostrar_optativas': '1',
    })
    req_pend.user = DummyUser()
    req_pend.session = {}
    progresso_mod.progresso(req_pend)

    grade_pend = contexto_capturado['filteredCurriculoGrade']
    periodos_pend = [p['periodo'] for p in grade_pend]
    codigos_p11 = {d['codigo'] for d in grade_pend[1]['disciplinas_pendentes']}
    print(
        f"    [Saída 2] Filtro Pendentes+Optativas -> períodos={periodos_pend} | "
        f"pendentes 11º período={sorted(codigos_p11)}"
    )
    # Apenas os períodos 10, 11 e 12 possuem disciplinas pendentes
    assert periodos_pend == [10, 11, 12]
    # No 11º período devem aparecer a obrigatória (MED1101) e a optativa (MED1199)
    assert codigos_p11 == {'MED1101', 'MED1199'}


def test_migracao_curso_10_periodos_preserva_ordem_e_equivalencias_no_9_e_10_periodo():
    """Valida compareCurriculos em curso de 10 períodos (ex.: Engenharia de Produção)."""
    df_atual_10p = pd.DataFrame([
        {
            'COD CURSO': '410',
            'NUM VERSAO': '2017/1',
            'COD DISCIPLINA': f"EPR{p:02d}01",
            'NOME DISCIPLINA': f"EPR{p:02d}01 - Engenharia do Período {p}",
            'NOME LIMPO': f"Engenharia do Período {p}",
            'NOME NORMALIZADO': normalizeText(f"Engenharia do Período {p}"),
            'PERIODO IDEAL_NUM': p,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Obrigatória',
        }
        for p in range(1, 11)
    ])
    df_novo_10p = pd.DataFrame([
        {
            'COD CURSO': '410',
            'NUM VERSAO': '2023/1',
            'COD DISCIPLINA': f"EPR{p:02d}99",
            'NOME DISCIPLINA': f"EPR{p:02d}99 - Engenharia do Período {p}",
            'NOME LIMPO': f"Engenharia do Período {p}",
            'NOME NORMALIZADO': normalizeText(f"Engenharia do Período {p}"),
            'PERIODO IDEAL_NUM': p,
            'CH TOTAL': 60,
            'TIPO DISCIPLINA': 'Obrigatória',
        }
        for p in range(1, 11)
    ])

    # Aluno concluiu todas até o 10º período, exceto a do 9º período
    historico_concluido = {f"EPR{p:02d}01" for p in range(1, 11) if p != 9}

    resultado = compareCurriculos(df_atual_10p, df_novo_10p, historico_concluido, pd.DataFrame())
    periodos_ordenados = [item['periodo_atual'] for item in resultado['comparacao']]

    # Verifica ordenação numérica estrita de 1 a 10
    assert periodos_ordenados == list(range(1, 11))
    assert resultado['resumo']['reaproveitadas'] == 10
    assert resultado['resumo']['aproveitadas_pelo_aluno'] == 9
    assert resultado['resumo']['aproveitamento'] == 90.0
    # Confirma que a disciplina do 10º período foi reaproveitada com período destino = 10
    item_p10 = [x for x in resultado['disciplinas_reaproveitadas'] if x['periodo_atual'] == 10][0]
    print("\n    [Entrada] Eng. Produção (10 períodos, 2017/1 -> 2023/1) | Concluídas: 1º ao 8º e 10º")
    print(
        f"    [Saída]   Períodos={periodos_ordenados} | "
        f"aproveitadas={resultado['resumo']['aproveitadas_pelo_aluno']}/{resultado['resumo']['reaproveitadas']} "
        f"({resultado['resumo']['aproveitamento']}%) | "
        f"10º período: {item_p10['codigo_atual']}->{item_p10['codigo_novo']} (dest={item_p10['periodo_novo']}º)"
    )
    assert item_p10['codigo_novo'] == 'EPR1099'
    assert item_p10['periodo_novo'] == 10


# =====================================================================
# TESTES DE VERSIONAMENTO, LEITURA REAL DE CSV E VIEW DE MIGRAÇÃO
# =====================================================================

def test_obter_proxima_versao_cronologica_e_versao_mais_recente(monkeypatch):
    """Valida a transição cronológica entre versões curriculares e o tratamento da versão mais recente."""
    import samg.frontend.common as common_mod

    monkeypatch.setattr(
        common_mod,
        'VERSION_MAPPING',
        {'20181': '2018/1', '20241': '2024/1'},
    )

    prox_2018, enc_2018 = obterProximaVersao('20181')
    prox_2024, enc_2024 = obterProximaVersao('20241')
    prox_inv, enc_inv = obterProximaVersao('19991')

    print("\n    [Entrada] Versões disponíveis=['20181', '20241']")
    print(
        f"    [Saída]   20181->({prox_2018}, {enc_2018}) | "
        f"20241->({prox_2024}, {enc_2024}) | 19991->({prox_inv}, {enc_inv})"
    )

    assert (prox_2018, enc_2018) == ('20241', True)
    assert (prox_2024, enc_2024) == (None, True)
    assert (prox_inv, enc_inv) == (None, False)


def test_leitura_real_csv_curriculo_e_equivalencias(tmp_path, monkeypatch):
    """Exercita carregaCurriculo e carregaEquivalencias lendo arquivos CSV reais em disco."""
    import samg.frontend.common as common_mod

    pasta_curriculos = tmp_path / 'curriculos_bsi'
    pasta_curriculos.mkdir(parents=True)

    csv_curriculo = pasta_curriculos / 'curriculos-bsi.csv'
    csv_curriculo.write_text(
        "COD CURSO,NUM VERSAO,COD DISCIPLINA,NOME DISCIPLINA,PERIODO IDEAL,CH TOTAL,TIPO DISCIPLINA\n"
        "310,2024/1,BIO0210,BIO0210 - Fundamentos de Biologia Celular,1,60,Obrigatória\n"
        "310,2024/1,BIO0305,BIO0305 - Bioinformática e Genômica,4,60,Obrigatória\n",
        encoding='utf-8-sig',
    )

    csv_equiv = pasta_curriculos / 'Relação de equivalência dos currículos.csv'
    csv_equiv.write_text(
        "COD_CURSO;NUM_VERSAO;NOME_DISCIPLINA;NOME_DISC_EQUIV\n"
        "310;2024/1;BIO0210 - Fundamentos de Biologia Celular;BIO0101 - Biologia Celular e Molecular\n"
        "310;2024/1;BIO0305 - Bioinformática e Genômica;\n",
        encoding='utf-8-sig',
    )

    monkeypatch.setattr(settings, 'MEDIA_ROOT', str(tmp_path))
    monkeypatch.setattr(common_mod, 'VERSION_MAPPING', {'20241': '2024/1'})

    df_curr = carregaCurriculo('2024/1')
    df_equiv = carregaEquivalencias()

    print(f"\n    [Entrada] CSVs reais gravados em '{pasta_curriculos.name}'")
    print(
        f"    [Saída]   curriculo_linhas={len(df_curr)} | periodos={df_curr['PERIODO IDEAL_NUM'].tolist()} | "
        f"equivalencias_validas={len(df_equiv)} ({df_equiv.iloc[0]['COD_ANTIGO']}->{df_equiv.iloc[0]['COD_NOVO']})"
    )

    assert df_curr is not None and len(df_curr) == 2
    assert df_curr['PERIODO IDEAL_NUM'].tolist() == [1, 4]
    assert df_curr.iloc[0]['NOME NORMALIZADO'] == 'fundamentos de biologia celular'
    assert df_equiv is not None and len(df_equiv) == 1
    assert df_equiv.iloc[0]['COD_ANTIGO'] == 'BIO0101'
    assert df_equiv.iloc[0]['COD_NOVO'] == 'BIO0210'
    assert df_equiv.iloc[0]['NUM_VERSAO'] == '2024/1'


def test_view_migracao_fluxo_completo_e_curriculo_mais_recente(
    curriculo_bio_2018, curriculo_bio_2024, tabela_equivalencias_bio, monkeypatch
):
    """Executa a view migracao(request) para aluno em grade antiga (2018/1) e em grade atual (2024/1)."""
    from django.http import HttpResponse
    from django.test import RequestFactory
    import samg.frontend.common as common_mod
    import samg.frontend.migracao as migracao_mod

    df_alunos_mock = pd.DataFrame([
        {
            'MATR ALUNO': '20193100001',
            'NOME PESSOA': 'Carlos Eduardo Lima',
            'COD CURSO': '310',
            'NUM VERSAO': '2018/1',
        },
        {
            'MATR ALUNO': '20243100002',
            'NOME PESSOA': 'Mariana Alves Costa',
            'COD CURSO': '310',
            'NUM VERSAO': '2024/1',
        },
    ])
    df_historico_mock = pd.DataFrame([
        {
            'MATR ALUNO': '20193100001',
            'COD ATIV CURRIC': 'BIO0101',
            'ANO_NUM': 2019,
            'PERIODO_NUM': 1,
            'SITUACAO_ITEM_NUM': 1,
            'DESCR SITUACAO': 'APV- Aprovado',
        },
    ])

    version_map = {'20181': '2018/1', '20241': '2024/1'}
    monkeypatch.setattr(common_mod, 'VERSION_MAPPING', version_map)
    monkeypatch.setattr(migracao_mod, 'VERSION_MAPPING', version_map)
    monkeypatch.setattr(migracao_mod, 'carregaBD', lambda: (df_alunos_mock, df_historico_mock, None))
    monkeypatch.setattr(
        migracao_mod,
        'carregaCurriculo',
        lambda v: curriculo_bio_2018.copy() if v == '20181' else curriculo_bio_2024.copy(),
    )
    monkeypatch.setattr(migracao_mod, 'carregaEquivalencias', lambda: tabela_equivalencias_bio.copy())

    contexto_capturado = {}

    def _spy_render(request, template_name, context):
        contexto_capturado.clear()
        contexto_capturado.update(context)
        return HttpResponse('OK', status=200)

    monkeypatch.setattr(migracao_mod, 'render', _spy_render)

    rf = RequestFactory()

    class DummyUser:
        is_authenticated = True
        username = '20193100001'

    # 1) Aluno na grade 2018/1 migrando para 2024/1
    req1 = rf.get('/migracao/', {'matr_aluno': '20193100001'})
    req1.user = DummyUser()
    req1.session = {}
    resp1 = migracao_mod.migracao(req1)
    assert resp1.status_code == 200
    resumo_1 = contexto_capturado['resumo']
    reap_1 = contexto_capturado['disciplinas_reaproveitadas']

    print("\n    [Entrada 1] View migracao() | Aluno 20193100001 (Biologia 2018/1 -> 2024/1)")
    print(
        f"    [Saída 1]   versoes={contexto_capturado['curriculo_atual']}->{contexto_capturado['curriculo_novo']} | "
        f"aproveitamento={resumo_1['aproveitamento']}% | reaproveitada={reap_1[0]['codigo_atual']}->{reap_1[0]['codigo_novo']}"
    )

    assert contexto_capturado['curriculo_atual'] == '2018/1'
    assert contexto_capturado['curriculo_novo'] == '2024/1'
    assert resumo_1['aproveitamento'] == 50.0
    assert len(reap_1) == 1
    assert reap_1[0]['codigo_novo'] == 'BIO0210'

    # 2) Aluno já na grade mais recente (2024/1)
    req2 = rf.get('/migracao/', {'matr_aluno': '20243100002'})
    req2.user = DummyUser()
    req2.session = {}
    resp2 = migracao_mod.migracao(req2)
    assert resp2.status_code == 200

    print("    [Entrada 2] View migracao() | Aluno 20243100002 (Biologia 2024/1 - última versão)")
    print(f"    [Saída 2]   message='{contexto_capturado['message']}'")

    assert contexto_capturado['message'] == 'O aluno já está no currículo mais recente.'

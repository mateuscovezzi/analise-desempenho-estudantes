"""
Sistema de Análise do Desempenho de Estudantes
Aluno: Mateus Covezzi de Arruda

Para executar: streamlit run app.py

RELATÓRIO INICIAL DA BASE (Etapa 1)
- Registros e colunas: 1.000 estudantes e 8 variáveis.
- Quantitativas: notas de matemática, leitura e escrita, de 0 a 100.
- Qualitativas nominais: gênero, grupo étnico, alimentação e curso preparatório.
- Qualitativa ordinal: escolaridade dos responsáveis.
- Valores ausentes: nenhum.
- Registros duplicados: nenhum.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Desempenho de Estudantes", page_icon="🎓", layout="wide")

# ------------------------------------------------------------------
# Nomes usados no sistema
# ------------------------------------------------------------------
# O caminho parte da pasta do app.py, então funciona no computador e no servidor
ARQUIVO = Path(__file__).parent / "StudentsPerformance.csv"
DISCIPLINAS = ["Matemática", "Leitura", "Escrita"]
CORES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#4a3aa7", "#e87ba4"]

# Tradução dos nomes das colunas
COLUNAS = {
    "gender": "Gênero",
    "race/ethnicity": "Grupo étnico",
    "parental level of education": "Escolaridade dos responsáveis",
    "lunch": "Alimentação",
    "test preparation course": "Curso preparatório",
    "math score": "Matemática",
    "reading score": "Leitura",
    "writing score": "Escrita",
}

# Tradução das categorias. A ordem aqui é a ordem em que elas aparecem no sistema.
CATEGORIAS = {
    "Gênero": {"female": "Feminino", "male": "Masculino"},
    "Grupo étnico": {f"group {letra}": f"Grupo {letra}" for letra in "ABCDE"},
    "Escolaridade dos responsáveis": {
        "some high school": "Ensino médio incompleto",
        "high school": "Ensino médio completo",
        "some college": "Superior incompleto",
        "associate's degree": "Superior de curta duração",
        "bachelor's degree": "Graduação",
        "master's degree": "Mestrado",
    },
    "Alimentação": {"standard": "Padrão", "free/reduced": "Gratuita ou com desconto"},
    "Curso preparatório": {"completed": "Concluiu", "none": "Não fez"},
}


# ------------------------------------------------------------------
# Dados (Pandas)
# ------------------------------------------------------------------
@st.cache_data   # guarda o resultado para não ler o arquivo a cada clique
def carregar_dados():
    """Lê o CSV e traduz os nomes das colunas e das categorias."""
    df = pd.read_csv(ARQUIVO, usecols=list(COLUNAS)).rename(columns=COLUNAS)
    for coluna, traducao in CATEGORIAS.items():
        df[coluna] = df[coluna].replace(traducao)
    return df


def classificar(coluna):
    """Diz se a variável é quantitativa, qualitativa nominal ou qualitativa ordinal."""
    if coluna in DISCIPLINAS:
        return "Quantitativa"
    if coluna == "Escolaridade dos responsáveis":   # é a única com uma ordem natural
        return "Qualitativa ordinal"
    return "Qualitativa nominal"


def limpar_filtros():
    """Volta a selecionar todas as categorias. É chamada pelo botão da barra lateral."""
    for coluna, traducao in CATEGORIAS.items():
        st.session_state[coluna] = list(traducao.values())


def aplicar_filtros(df):
    """Cria os cinco filtros e devolve só os registros que atendem a todos eles."""
    st.sidebar.header("Filtros")
    st.sidebar.button("Limpar filtros", on_click=limpar_filtros)

    df_filtrado = df
    for coluna, traducao in CATEGORIAS.items():
        opcoes = list(traducao.values())
        if coluna not in st.session_state:
            st.session_state[coluna] = opcoes
        escolhidas = st.sidebar.multiselect(coluna, opcoes, key=coluna, placeholder="Escolha as categorias")
        # Cada filtro é aplicado sobre o resultado do anterior
        df_filtrado = df_filtrado[df_filtrado[coluna].isin(escolhidas)]
    return df_filtrado


def calcular_estatisticas(notas):
    """Recebe as notas de uma disciplina e devolve todas as medidas."""
    q1, q2, q3 = np.percentile(notas, [25, 50, 75])
    return {
        "Média": notas.mean(),
        "Mediana": notas.median(),
        "Moda": ", ".join(str(valor) for valor in notas.mode()),   # pode haver mais de uma
        "Mínimo": notas.min(),
        "Máximo": notas.max(),
        "Amplitude": notas.max() - notas.min(),
        "Variância amostral": notas.var(),
        "Desvio padrão amostral": notas.std(),
        "1º quartil": q1,
        "2º quartil": q2,
        "3º quartil": q3,
    }


def formatar(valor):
    """Mostra os números com vírgula. Só os decimais aparecem com duas casas."""
    if isinstance(valor, (str, int, np.integer)):
        return str(valor)
    return "-" if pd.isna(valor) else f"{valor:.2f}".replace(".", ",")


def contar_discrepantes(notas):
    """Conta as notas fora dos limites do boxplot (1,5 vez a amplitude interquartílica)."""
    q1, q3 = np.percentile(notas, [25, 75])
    aiq = q3 - q1
    return ((notas < q1 - 1.5 * aiq) | (notas > q3 + 1.5 * aiq)).sum()


# ------------------------------------------------------------------
# Gráficos (Matplotlib)
# ------------------------------------------------------------------
def mostrar(fig):
    """Exibe o gráfico em parte da largura da página, para caber na tela, e libera a memória."""
    coluna, _ = st.columns([2, 1])
    coluna.pyplot(fig)
    plt.close(fig)


def grafico_medias(df):
    """Barras com a média de cada disciplina."""
    medias = df[DISCIPLINAS].mean()
    fig, ax = plt.subplots(figsize=(8, 4))
    barras = ax.bar(medias.index, medias.values, color=CORES[0], width=0.5)
    ax.bar_label(barras, labels=[formatar(v) for v in medias], padding=3)
    ax.set_title("Média das notas por disciplina")
    ax.set_ylabel("Nota média (0 a 100)")
    ax.set_ylim(0, 100)
    mostrar(fig)


def grafico_histograma(notas, disciplina, intervalos):
    """Distribuição das notas de uma disciplina, com a média marcada."""
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(notas, bins=intervalos, color=CORES[0], edgecolor="white")
    ax.axvline(notas.mean(), color="black", linestyle="--", label=f"Média ({formatar(notas.mean())})")
    ax.set_title(f"Distribuição das notas de {disciplina.lower()}")
    ax.set_xlabel("Nota")
    ax.set_ylabel("Quantidade de estudantes")
    ax.legend()
    mostrar(fig)


def grafico_boxplot(df, disciplinas):
    """Serve para uma disciplina ou para as três juntas."""
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.boxplot([df[d] for d in disciplinas], tick_labels=disciplinas, widths=0.4)
    ax.set_title("Boxplot das notas")
    ax.set_ylabel("Nota")
    mostrar(fig)


def grafico_dispersao(df, disciplina_x, disciplina_y):
    """Cada ponto é um estudante, com as notas de duas disciplinas."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.scatter(df[disciplina_x], df[disciplina_y], color=CORES[0], alpha=0.5, s=20)
    ax.set_title(f"Relação entre {disciplina_x.lower()} e {disciplina_y.lower()}")
    ax.set_xlabel(f"Nota de {disciplina_x.lower()}")
    ax.set_ylabel(f"Nota de {disciplina_y.lower()}")
    mostrar(fig)


def mapa_correlacao(correlacao):
    """Matriz de correlação em cores, com o valor escrito em cada quadrado."""
    fig, ax = plt.subplots(figsize=(6, 4.5))
    imagem = ax.imshow(correlacao, cmap="RdBu", vmin=-1, vmax=1)
    fig.colorbar(imagem, label="Coeficiente de correlação")
    ax.set_xticks(range(3), DISCIPLINAS)
    ax.set_yticks(range(3), DISCIPLINAS)
    for linha in range(3):
        for coluna in range(3):
            valor = correlacao.iloc[linha, coluna]
            ax.text(coluna, linha, formatar(valor), ha="center", va="center",
                    color="white" if abs(valor) > 0.6 else "black")
    ax.set_title("Correlação entre as notas das disciplinas")
    mostrar(fig)


def grafico_grupos(medias, variavel):
    """Barras agrupadas: os grupos ficam lado a lado em cada disciplina, um de cada cor."""
    posicoes = np.arange(len(DISCIPLINAS))
    largura = 0.8 / len(medias)
    ordem_cores = list(CATEGORIAS[variavel].values())   # cada grupo mantém a mesma cor com qualquer filtro

    fig, ax = plt.subplots(figsize=(10, 4.8))
    for i, grupo in enumerate(medias.index):
        deslocamento = (i - (len(medias) - 1) / 2) * largura
        notas = medias.loc[grupo, DISCIPLINAS]
        barras = ax.bar(posicoes + deslocamento, notas, width=largura * 0.92,
                        color=CORES[ordem_cores.index(grupo)], label=grupo)
        ax.bar_label(barras, labels=[f"{nota:.1f}".replace(".", ",") for nota in notas], padding=2, fontsize=8)
    ax.set_xticks(posicoes, DISCIPLINAS)
    ax.set_title(f"Nota média em cada disciplina, por {variavel.lower()}")
    ax.set_ylabel("Nota média (0 a 100)")
    ax.set_ylim(0, 100)
    ax.legend(ncols=3, loc="upper center", bbox_to_anchor=(0.5, -0.08), frameon=False)
    fig.tight_layout()
    mostrar(fig)


# ------------------------------------------------------------------
# Seções do sistema
# ------------------------------------------------------------------
def pagina_inicial(df, df_filtrado):
    """Apresentação do sistema e da base."""
    st.header("Página inicial")
    st.markdown(
        "Este sistema analisa as notas de **matemática, leitura e escrita** de um grupo de estudantes. "
        "É possível filtrar os dados, ver estatísticas e gráficos e comparar grupos, sem precisar programar."
    )
    st.info("Escolha uma seção na barra lateral. Os filtros valem para todas as seções.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Estudantes na base", len(df))
    col2.metric("Estudantes após os filtros", len(df_filtrado))
    col3.metric("Variáveis", df.shape[1])

    st.divider()
    with st.expander("O que tem em cada seção", expanded=True):
        st.markdown(
            """
            - **Exploração dos dados:** tabela, tipos das variáveis, valores ausentes e duplicados.
            - **Estatística descritiva:** média, mediana, desvio padrão e outras medidas.
            - **Visualização gráfica:** barras, histograma, boxplot, dispersão e correlação.
            - **Comparação de grupos:** médias por curso preparatório, gênero e outras variáveis.
            - **Conclusões:** principais resultados da análise.
            """
        )
    with st.expander("Sobre a base de dados"):
        st.markdown(
            "**Students Performance in Exams**, disponível no "
            "[Kaggle](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams). "
            "Cada linha é um estudante, com cinco características e três notas, de 0 a 100."
        )


def exploracao(df, df_filtrado):
    """Tabela de registros e informações sobre as variáveis."""
    st.header("Exploração dos dados")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Linhas", len(df_filtrado))
    col2.metric("Colunas", df_filtrado.shape[1])
    col3.metric("Valores ausentes", int(df_filtrado.isnull().sum().sum()))
    col4.metric("Duplicados na base", int(df.duplicated().sum()))

    st.subheader("Registros")
    if st.checkbox("Mostrar a tabela completa"):
        st.dataframe(df_filtrado, hide_index=True)
    else:
        quantidade = st.slider("Quantidade de registros", min_value=5, max_value=50, value=10)
        st.dataframe(df_filtrado.head(quantidade), hide_index=True)
    st.write(f"Os filtros mantiveram **{len(df_filtrado)}** de **{len(df)}** estudantes.")

    st.download_button("Baixar dados filtrados", df_filtrado.to_csv(index=False).encode("utf-8-sig"),
                       file_name="dados_filtrados.csv", mime="text/csv")

    st.subheader("Variáveis")
    st.dataframe(pd.DataFrame({
        "Variável": df.columns,
        "Nome original": list(COLUNAS),
        "Classificação": [classificar(c) for c in df.columns],
        "Tipo de dado": [f"Número inteiro ({tipo})" if c in DISCIPLINAS else f"Texto ({tipo})"
                         for c, tipo in df.dtypes.items()],
        "Valores ausentes": df_filtrado.isnull().sum().values,
    }), hide_index=True)

    with st.expander("O que significam estas informações"):
        st.markdown(
            """
            - **Tipo de dado:** como o computador guarda a informação. Entre parênteses está o nome usado pelo Pandas,
              a biblioteca que lê a tabela.
            - **Quantitativa:** é um número que mede algo, como uma nota.
            - **Qualitativa nominal:** é uma categoria sem ordem, como o tipo de alimentação.
            - **Qualitativa ordinal:** é uma categoria com ordem, como a escolaridade.
            - **Valores ausentes:** quantidade de informações que faltam.
            """
        )
    with st.expander("Categorias de cada variável"):
        for coluna, traducao in CATEGORIAS.items():
            st.write(f"**{coluna}:** {', '.join(traducao.values())}")


def estatistica(df):
    """Indicadores de uma disciplina e comparação entre as três."""
    st.header("Estatística descritiva")
    disciplina = st.selectbox("Disciplina", DISCIPLINAS)
    medidas = calcular_estatisticas(df[disciplina])

    nomes = ["Média", "Mediana", "Desvio padrão amostral", "Mínimo", "Máximo"]
    for caixa, nome in zip(st.columns(5), nomes):
        caixa.metric(nome.replace(" amostral", ""), formatar(medidas[nome]))

    if len(df) < 2:
        st.warning("Com apenas um estudante, não é possível calcular a variância e o desvio padrão.")

    st.subheader("Comparação entre as disciplinas")
    tabela = pd.DataFrame({d: calcular_estatisticas(df[d]) for d in DISCIPLINAS})
    st.dataframe(tabela.map(formatar), height=423)   # altura para mostrar as 11 medidas sem rolagem

    with st.expander("O que significa cada medida"):
        st.markdown(
            """
            - **Média:** soma das notas dividida pela quantidade de estudantes.
            - **Mediana e 2º quartil:** nota que fica no meio. Metade dos estudantes tirou até esse valor.
            - **Moda:** nota que mais se repete. Quando há empate, aparecem todas.
            - **Amplitude:** diferença entre a maior e a menor nota.
            - **Variância e desvio padrão:** mostram o quanto as notas se afastam da média.
            - **1º e 3º quartis:** 25% e 75% dos estudantes tiraram até esses valores.
            """
        )


def visualizacao(df):
    """Os cinco tipos de gráfico, um de cada vez."""
    st.header("Visualização gráfica")
    tipo = st.radio("Escolha o gráfico", ["Médias", "Histograma", "Boxplot", "Dispersão", "Correlação"],
                    horizontal=True)

    if len(df) < 3 and tipo != "Médias":
        st.warning("Este gráfico precisa de pelo menos três estudantes. Amplie os filtros.")
        return

    if tipo == "Médias":
        st.subheader("Médias das disciplinas")
        grafico_medias(df)
        medias = df[DISCIPLINAS].mean()
        diferenca = medias.max() - medias.min()
        st.write(f"A diferença entre a maior e a menor média é de **{formatar(diferenca)} pontos**.")

    elif tipo == "Histograma":
        st.subheader("Distribuição das notas")
        disciplina = st.selectbox("Disciplina", DISCIPLINAS)
        intervalos = st.slider("Quantidade de intervalos", min_value=5, max_value=40, value=15)
        grafico_histograma(df[disciplina], disciplina, intervalos)
        assimetria = df[disciplina].skew()
        if pd.notna(assimetria):
            st.write(f"Assimetria: **{formatar(assimetria)}**. Perto de zero, a distribuição é aproximadamente "
                     "simétrica. Valores negativos indicam uma cauda nas notas baixas, e positivos, nas notas altas.")

    elif tipo == "Boxplot":
        st.subheader("Quartis e valores discrepantes")
        disciplina = st.selectbox("Disciplina", DISCIPLINAS + ["As três disciplinas"])
        escolhidas = DISCIPLINAS if disciplina == "As três disciplinas" else [disciplina]
        grafico_boxplot(df, escolhidas)
        for d in escolhidas:
            q1, q2, q3 = np.percentile(df[d], [25, 50, 75])
            st.write(f"**{d}:** mediana {formatar(q2)}, amplitude interquartílica {formatar(q3 - q1)} e "
                     f"{contar_discrepantes(df[d])} possíveis valores discrepantes.")

    elif tipo == "Dispersão":
        st.subheader("Relação entre duas disciplinas")
        col1, col2 = st.columns(2)
        disciplina_x = col1.selectbox("Eixo horizontal", DISCIPLINAS, index=0)
        disciplina_y = col2.selectbox("Eixo vertical", DISCIPLINAS, index=1)
        if disciplina_x == disciplina_y:
            st.warning("Escolha duas disciplinas diferentes.")
        else:
            grafico_dispersao(df, disciplina_x, disciplina_y)
            st.write("Cada ponto é um estudante. O gráfico mostra se as notas estão relacionadas, "
                     "mas não prova que uma disciplina influencia a outra.")

    else:
        st.subheader("Correlação de Pearson")
        correlacao = df[DISCIPLINAS].corr()
        st.dataframe(correlacao.style.format(formatar))
        mapa_correlacao(correlacao)
        st.write("Valores perto de 1 indicam que as duas notas sobem juntas. "
                 "Valores perto de 0 indicam pouca relação linear.")


def comparacao(df):
    """Médias das disciplinas em cada grupo da variável escolhida."""
    st.header("Comparação de grupos")
    opcoes = ["Curso preparatório", "Gênero", "Escolaridade dos responsáveis", "Alimentação", "Grupo étnico"]
    variavel = st.selectbox("Comparar por", opcoes)

    ordem = [c for c in CATEGORIAS[variavel].values() if c in df[variavel].values]
    medias = df.groupby(variavel)[DISCIPLINAS].mean().loc[ordem]
    quantidades = df[variavel].value_counts().loc[ordem]

    st.subheader("Quantidade de estudantes")
    for caixa, grupo in zip(st.columns(len(ordem)), ordem):
        caixa.metric(grupo, int(quantidades[grupo]))
    if quantidades.min() < 30:
        st.warning("Há grupos com menos de 30 estudantes. As médias deles podem variar bastante.")

    st.subheader("Médias por grupo")
    tabela = medias.copy()
    tabela.insert(0, "Estudantes", quantidades)
    st.dataframe(tabela.reset_index().style.format(formatar), hide_index=True)
    st.info("Como ler o gráfico: cada cor é um grupo. Em cada disciplina, compare a altura das barras. "
            "A barra mais alta é a do grupo com a maior nota média.")
    grafico_grupos(medias, variavel)

    st.subheader("Interpretação")
    if len(ordem) < 2:
        st.info("Só há um grupo com os filtros atuais. Selecione mais categorias para comparar.")
        return
    for disciplina in DISCIPLINAS:
        notas = medias[disciplina]
        st.write(f"**{disciplina}:** a maior média é do grupo **{notas.idxmax()}** ({formatar(notas.max())}), "
                 f"e a menor, do grupo **{notas.idxmin()}** ({formatar(notas.min())}). "
                 f"A diferença é de {formatar(notas.max() - notas.min())} pontos.")
    st.caption("A comparação é descritiva. Ela não prova que a característica do grupo causou a diferença.")


def conclusoes(df, total):
    """Conclusões calculadas com os dados filtrados."""
    st.header("Conclusões da análise")
    if len(df) == total:
        st.info("As conclusões abaixo consideram a base completa. Elas mudam quando os filtros são alterados.")
    else:
        st.info(f"As conclusões abaixo consideram apenas os filtros atuais. Estudantes selecionados: {len(df)}.")

    # 1. Desempenho médio
    medias = df[DISCIPLINAS].mean()
    st.subheader("1. Desempenho por disciplina")
    st.markdown(
        f"""
        - **Resultado:** a maior média é a de **{medias.idxmax().lower()}** ({formatar(medias.max())}), e a menor é a de
          **{medias.idxmin().lower()}** ({formatar(medias.min())}).
        - **Interpretação:** a diferença entre elas é de {formatar(medias.max() - medias.min())} pontos,
          em uma escala de 0 a 100.
        - **Implicação prática:** a disciplina com menor média pode ser a primeira a receber aulas de reforço.
        - **Limitação:** as provas podem ter dificuldades diferentes. Uma média menor não prova que os
          estudantes sabem menos daquela disciplina.
        """
    )

    # 2. Curso preparatório
    st.subheader("2. Curso preparatório")
    grupos = df.groupby("Curso preparatório")[DISCIPLINAS].mean()
    if len(grupos) < 2:
        st.warning("Os filtros deixaram só um dos grupos, então não é possível comparar.")
    else:
        diferenca = grupos.loc["Concluiu"] - grupos.loc["Não fez"]
        if (diferenca > 0).all():
            leitura = "quem concluiu o curso teve média maior nas três disciplinas"
        elif (diferenca < 0).all():
            leitura = "quem concluiu o curso teve média menor nas três disciplinas"
        else:
            leitura = "o resultado muda conforme a disciplina"
        st.markdown(
            f"""
            - **Resultado:** a diferença entre quem concluiu e quem não fez o curso é de
              {formatar(diferenca['Matemática'])} pontos em matemática, {formatar(diferenca['Leitura'])} em leitura e
              {formatar(diferenca['Escrita'])} em escrita.
            - **Interpretação:** {leitura}. A maior diferença aparece em **{diferenca.abs().idxmax().lower()}**.
            - **Implicação prática:** vale a pena a escola avaliar os resultados do curso antes de decidir
              se deve ampliá-lo.
            - **Limitação:** não é possível dizer que o curso causou a diferença. Os estudantes que fizeram o curso
              podem ser, por exemplo, os mais dedicados.
            """
        )

    # 3. Correlação
    st.subheader("3. Relação entre as disciplinas")
    correlacao = df[DISCIPLINAS].corr()
    pares = {(a, b): correlacao.loc[a, b] for a, b in
             [("Matemática", "Leitura"), ("Matemática", "Escrita"), ("Leitura", "Escrita")]}
    pares = {par: valor for par, valor in pares.items() if pd.notna(valor)}
    if len(df) < 3 or not pares:
        st.warning("Há poucos estudantes para calcular a correlação.")
    else:
        (a, b), valor = max(pares.items(), key=lambda item: item[1])
        if valor >= 0.7:
            leitura = "quem vai bem em uma dessas disciplinas costuma ir bem na outra"
        elif valor >= 0.3:
            leitura = "existe alguma relação entre as notas, mas ela não é forte"
        else:
            leitura = "a relação linear entre as notas é fraca neste grupo"
        st.markdown(
            f"""
            - **Resultado:** a maior correlação é entre **{a.lower()} e {b.lower()}** ({formatar(valor)}).
            - **Interpretação:** {leitura}.
            - **Implicação prática:** acompanhar uma das notas pode ajudar a perceber dificuldades também na outra.
            - **Limitação:** correlação não é causa. Outros fatores podem influenciar as duas notas ao mesmo tempo.
            """
        )

    if len(df) < 30:
        st.warning("Há menos de 30 estudantes selecionados. Com poucos dados, os resultados são menos estáveis.")


# ------------------------------------------------------------------
# Programa principal
# ------------------------------------------------------------------
def main():
    """Carrega os dados, aplica os filtros e mostra a seção escolhida."""
    st.title("🎓 Sistema de Análise do Desempenho de Estudantes")
    st.write("Consulta e comparação das notas de matemática, leitura e escrita.")

    try:
        df = carregar_dados()
    except FileNotFoundError:
        st.error(f"O arquivo {ARQUIVO.name} não foi encontrado. Coloque-o na mesma pasta do app.py.")
        st.stop()
    except ValueError:   # arquivo vazio, com outro formato ou sem alguma das colunas
        st.error(f"Não foi possível ler o arquivo {ARQUIVO.name}. Verifique se ele é o original do Kaggle.")
        st.stop()

    st.sidebar.title("Menu")
    secao = st.sidebar.radio("Seções", ["Página inicial", "Exploração dos dados", "Estatística descritiva",
                                        "Visualização gráfica", "Comparação de grupos", "Conclusões"])
    df_filtrado = aplicar_filtros(df)

    if df_filtrado.empty:
        st.warning("Nenhum estudante atende a esses filtros. Selecione mais categorias ou clique em Limpar filtros.")
        st.stop()

    if secao == "Página inicial":
        pagina_inicial(df, df_filtrado)
    elif secao == "Exploração dos dados":
        exploracao(df, df_filtrado)
    elif secao == "Estatística descritiva":
        estatistica(df_filtrado)
    elif secao == "Visualização gráfica":
        visualizacao(df_filtrado)
    elif secao == "Comparação de grupos":
        comparacao(df_filtrado)
    else:
        conclusoes(df_filtrado, len(df))


if __name__ == "__main__":
    main()

# Sistema de Análise do Desempenho de Estudantes

**Estudante:** Mateus Covezzi de Arruda

**Curso:** Curso de Extensão em Análise de Dados com Python – IFPB

**Professor:** José Thiago Holanda

**Acesse o sistema:** https://desempenho-estudantes.streamlit.app

## Objetivo

Sistema web para explorar as notas de matemática, leitura e escrita de um grupo de estudantes. Ele permite filtrar os dados, ver estatísticas e gráficos e comparar grupos, sem precisar programar.

## Base de dados

**Students Performance in Exams**, disponível no Kaggle:
https://www.kaggle.com/datasets/spscientist/students-performance-in-exams

A base tem 1.000 estudantes e 8 variáveis: gênero, grupo étnico, escolaridade dos responsáveis, tipo de alimentação, participação em curso preparatório e as três notas, de 0 a 100. Não há valores ausentes nem registros duplicados. No sistema, os nomes das colunas e das categorias aparecem em português.

## Tecnologias

- Python
- Streamlit (interface)
- Pandas e NumPy (dados e cálculos)
- Matplotlib (gráficos)

## Instalação

1. Instale o Python 3.10 ou superior.
2. Baixe o projeto e abra o terminal na pasta em que está o `app.py`.
3. Instale as bibliotecas:

```
python -m pip install -r requirements.txt
```

## Execução

```
python -m streamlit run app.py
```

O sistema abre no navegador, no endereço http://localhost:8501.

## Funcionalidades

- Cinco filtros combinados na barra lateral, com um botão para limpar.
- **Exploração dos dados:** tabela, tipos das variáveis, valores ausentes, duplicados e download dos dados filtrados.
- **Estatística descritiva:** indicadores por disciplina e tabela comparativa.
- **Visualização gráfica:** barras, histograma, boxplot, dispersão e mapa de correlação.
- **Comparação de grupos:** tabela, quantidade de estudantes e gráfico por variável.
- **Conclusões:** resultados que mudam conforme os filtros.

## Principais resultados

Com a base completa:

- Leitura tem a maior média (69,17), e matemática, a menor (66,09).
- Quem concluiu o curso preparatório teve média maior nas três disciplinas. A maior diferença foi em escrita, de 9,91 pontos.
- Leitura e escrita têm a maior correlação (0,95).

## Limitações

A análise é descritiva. Ela mostra diferenças e relações, mas não prova as causas. A base também não informa a escola, o ano nem como os estudantes foram escolhidos, então os resultados não devem ser generalizados.

## Arquivos

```
projeto_streamlit/
├── app.py
├── StudentsPerformance.csv
├── requirements.txt
└── README.md
```

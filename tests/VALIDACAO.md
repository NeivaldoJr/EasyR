# Protocolo de Validação Estatística — EasyR

Este documento organiza a comparação dos resultados gerados pelos scripts do **EasyR** frente a softwares de referência (**Sisvar**, **ExpDes.pt** e exemplos clássicos de literatura como *Pimentel-Gomes* e *Banzatto & Kronka*). Essa tabela serve tanto para conferência técnica antes da v1.0 quanto como base para a seção de validação do futuro artigo científico.

## 1. Como executar os testes automatizados

Dê um clique duplo em [`rodar_testes.bat`](../rodar_testes.bat) na raiz do projeto (ou execute `python -m unittest discover -s tests -v`).

A suíte verifica automaticamente:
- Validações de segurança (`alfa`, cores hexadecimais, parâmetros de modelo).
- Regras estatísticas críticas (ordem `Bloco + Tratamento`, `set.seed(2026)` no Dunnett, salvamento com data/hora local).
- Completude das traduções nos 4 idiomas (PT, EN, ES, DE) no catálogo e nas dicas da interface.
- *Parse* sintático no R para **96 variações de scripts** (todas as 16 análises + variantes como DQL, Scott-Knott no Fatorial/Subdividida, Linear-Platô, Logística e exportação Excel/CSV nos 4 idiomas).
- Geração de Planilha Modelo (`.xlsx`) para todas as 16 análises.
- Leitura de planilhas CSV (`LeitorPlanilha`) com vírgula decimal e células vazias.
- *Golden Tests* no R (Descritiva, Levene/Box-Cox, Scott-Knott base R, Regressão Linear-Platô e Logística, LS-Means e exportação CSV com data/hora local; os testes completos com `agricolae` / `ggplot2` rodam automaticamente quando esses pacotes estiverem instalados na biblioteca do R).

---

## 2. Matriz de Validação Comparativa (EasyR vs. Referência)

Use os arquivos de `tests/dados_exemplo/` e/ou exemplos publicados de livros e preencha os valores conferidos no RStudio e no software de referência:

| # | Análise | Conjunto de Dados | Referência (Sisvar / ExpDes.pt / Livro) | F / Estatística (EasyR) | F / Estatística (Ref.) | p-valor (EasyR) | p-valor (Ref.) | Letras / Conclusão idênticas? | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | DIC (Tukey) | `dbc_dic_exemplo.csv` | Sisvar / ExpDes.pt | | | | | | ⬜ Pendente |
| 2 | DBC (Balanceado) | `dbc_dic_exemplo.csv` | Sisvar / ExpDes.pt | | | | | | ⬜ Pendente |
| 3 | DBC (Parcela perdida) | `dbc_parcela_perdida.csv` | `aov(Y ~ Bloco + Trat)` / Sisvar | | | | | | ⬜ Pendente |
| 4 | DQL (Quadrado Latino) | Planilha Modelo DQL | Sisvar / ExpDes.pt | | | | | | ⬜ Pendente |
| 5 | Fatorial Duplo (DBC) | `fatorial_subdividida_exemplo.csv` | Sisvar / ExpDes.pt | | | | | | ⬜ Pendente |
| 6 | Parcela Subdividida | `fatorial_subdividida_exemplo.csv` | Sisvar / ExpDes.pt | | | | | | ⬜ Pendente |
| 7 | Regressão (Polinomial / Platô / Logística) | `regressao_exemplo.csv` | Sisvar / ExpDes.pt / R `nls` | | | | | | ⬜ Pendente |
| 8 | Tukey | `dbc_dic_exemplo.csv` | Sisvar / `agricolae` | | | | | | ⬜ Pendente |
| 9 | Scott-Knott | `dbc_dic_exemplo.csv` | Sisvar / `ScottKnott` | | | | | | ⬜ Pendente |
| 10 | Dunnett | `dbc_dic_exemplo.csv` | `multcomp::glht` | | | | | | ⬜ Pendente |
| 11 | Scheffé | `dbc_dic_exemplo.csv` | `agricolae::scheffe.test` | | | | | | ⬜ Pendente |
| 12 | PCA | `multivariada_exemplo.csv` | `stats::prcomp` | | | | | | ⬜ Pendente |
| 13 | Correlação | `multivariada_exemplo.csv` | `stats::cor.test` | | | | | | ⬜ Pendente |
| 14 | Agrupamento (Cluster) | `multivariada_exemplo.csv` | `stats::hclust` | | | | | | ⬜ Pendente |
| 15 | Normalidade e Teste *t* | `multivariada_exemplo.csv` | `stats::shapiro.test` / `t.test` | | | | | | ⬜ Pendente |
| 16 | Descritiva / Boxplot | `dbc_dic_exemplo.csv` | R base / Excel | Média Controle = 12,55 | Média Controle = 12,55 | — | — | Sim | ✅ Validado |


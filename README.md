# Asymptora: métodos

Notebooks que refazem os números do [www.asymptora.com](https://www.asymptora.com) a partir das séries públicas de [asymptora/dados](https://github.com/asymptora/dados), sem usar o código do site.

Copyright (c) 2026 Higor Cazuza e Janaína Cazuza.

## Notebooks

| Notebook | Pergunta | Responsável |
|---|---|---|
| [Preço](notebooks/preco.ipynb) | Como o PLD se formou, e quanto a solar e a eólica capturaram no Nordeste? | Higor Cazuza |
| [Hidrologia](notebooks/hidrologia.ipynb) | O armazenamento está fora do normal para a data? | Higor Cazuza |
| [Operação e rede](notebooks/operacao-e-rede.ipynb) | Quanta flexibilidade o sistema precisou, e o que limitou a geração eólica e solar? | Janaína Cazuza |
| [Distribuição](notebooks/distribuicao.ipynb) | A qualidade do fornecimento está dentro do limite regulado? | Janaína Cazuza |
| [SIN no dia](notebooks/sin-no-dia.ipynb) | O que aconteceu em 29/12/2026, e quão incomum foi? | Higor Cazuza e Janaína Cazuza |

Todos seguem a mesma ordem: pergunta, leitura, checagem, fórmula e cálculo, resultado, comparação com o site, sensibilidade, limites e ambiente.

## Registros

Um teste de hipótese só é confirmatório quando a pergunta, os dados e a regra foram escritos antes. O registro é depositado no Zenodo antes do primeiro dado, junto com o cálculo, e não muda depois.

| Registro | Pergunta | Responsável |
|---|---|---|
| [Revisão dos cortes](registros/revisao-dos-cortes.md) | A primeira publicação dos cortes subestima o valor consolidado? | Janaína Cazuza |

## Refazer

Precisa de Python 3.12, git e internet na primeira vez, para baixar os dados.

```bash
git clone https://github.com/asymptora/metodos.git
cd metodos
python3.12 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
python executar.py
```

O comando executa todos os notebooks do zero, confere os resultados com os guardados e grava uma versão para leitura em `html/`.

## O que garante que o resultado se repete

| Parte | Como é fixada |
|---|---|
| Dados | Um commit do `asymptora/dados`, escrito inteiro no notebook. O git confere o conteúdo pelo hash, e um arquivo mudado depois de baixado é recusado |
| Bibliotecas | Versão exata e hash de cada uma, em `requirements.txt` |
| Sorteios | Semente escrita no notebook |
| Resultado | Guardado no próprio notebook e comparado com o de uma execução nova |

## O que é testado

Em cada pull request, em cada mudança da `main` e toda segunda-feira, a automação executa tudo do zero. Ela para quando:

- um indicador, uma faixa ou um ponto de gráfico difere do site em mais de 0,000001, salvo o que sai de sorteio, com a tolerância escrita no notebook;
- falta comparar algum indicador ou gráfico da página;
- um número escrito no texto não é o calculado;
- o resultado guardado não é o desta execução;
- o notebook sai do modelo ou importa o cálculo do site.

Os testes em `testes/` põem erros de propósito e conferem que a comparação os percebe.

## Conferência diária com o site

Todo dia, às 18h43 de Brasília, `python diario.py` baixa os arquivos que o [www.asymptora.com](https://www.asymptora.com) mostra e refaz a conta dos cinco notebooks para a data e a versão dos dados que cada página declara. Só rodam as células de que a comparação depende: as figuras, a sensibilidade e os números do texto são da data do notebook.

O resultado fica no ramo [`conferencia`](https://github.com/asymptora/metodos/tree/conferencia), um arquivo por dia, e aparece na página [Método](https://www.asymptora.com/metodo/). Uma diferença acima de 0,000001, ou uma conta que não termina, abre uma issue. O intervalo da rampa sai de sorteio e tem a tolerância escrita no notebook.

**O que os testes não provam.** Eles conferem a conta, e não a escolha do método, que está discutida nas seções de sensibilidade e de limites de cada notebook. Um erro da fonte que a coleta não marcou passaria pelas duas contas.

## Versões

Cada notebook vale para a versão dos dados escrita nele. Notebook publicado não muda em silêncio: uma mudança sai como versão nova deste repositório, `vN.N`, com o que mudou.

## Citar

O arquivo [`CITATION.cff`](CITATION.cff) traz a citação, com os dois autores. Cite a versão que usou.

**In English.** Five notebooks that recompute, from public data and without the website's code, the figures shown on Asymptora's panels of the Brazilian power sector. The notebooks are in Portuguese.

## Conferência pelo outro autor

Nenhum notebook entra na `main` sem que o outro autor o execute na própria máquina e revise o cálculo e o texto. É conferência interna, e não revisão por pares.

| Notebook | Versão | Quem refez | Data | Resultado |
|---|---|---|---|---|
| Preço | 1.0 | Janaína Cazuza | 30/12/2026 | No commit `f941715`, os números coincidem. No texto, pediu a fonte da diferença entre CMO e PLD e a contagem das horas fora do piso. |
| Hidrologia | 1.0 | Janaína Cazuza | 30/12/2026 | No commit `f941715`, os números coincidem. No texto, corrigiu a leitura da Figura 1 e pediu a fonte de uma frase, que saiu. |
| SIN no dia | 1.0 | Janaína Cazuza | 30/12/2026 | No commit `f941715`, os números coincidem. No texto, corrigiu as datas da seção 7.1. |
| Operação e rede | 1.0 | Higor Cazuza | 31/12/2026 | No commit `a53223b`, os números coincidem. No texto, pediu cinco ajustes, entre eles o teste dos três campos do corte em 365 dias. |
| Distribuição | 1.0 | Higor Cazuza | 31/12/2026 | No commit `a53223b`, os números coincidem. Sem ajuste no texto. Os itens do Prodist não foram conferidos no original. |

## Licenças

O código é MIT (`LICENSE`). Textos e figuras são CC BY 4.0. Os dados do ONS e da CCEE mantêm a licença da fonte, Creative Commons Atribuição. Os da ANEEL, e as séries derivadas deles, seguem a Open Database License (ODbL) 1.0.

## Contribuir

Valem as regras do [CONTRIBUTING.md do asymptora/dados](https://github.com/asymptora/dados/blob/main/CONTRIBUTING.md).

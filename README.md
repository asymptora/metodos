# Asymptora: métodos

[![ci](https://github.com/asymptora/metodos/actions/workflows/ci.yml/badge.svg)](https://github.com/asymptora/metodos/actions/workflows/ci.yml)

Cinco notebooks que refazem, por outro caminho, os números dos painéis do
[www.asymptora.com](https://www.asymptora.com), a partir das séries públicas de
[asymptora/dados](https://github.com/asymptora/dados). Cada um parte de uma pergunta, mostra a conta, compara o
resultado com o site e mede o quanto a conclusão depende das escolhas feitas.

**In English.** Five notebooks that recompute, from public data and without the website's code, the figures shown
on Asymptora's panels of the Brazilian power sector. Each one states a question, rewrites the formulas, compares
every value with the published one and tests how far the conclusion depends on the choices made. The repository
also holds the preregistration of our first confirmatory study. The notebooks are in Portuguese. There is a
[guide in English](README.en.md).

Copyright (c) 2026 Higor Cazuza e Janaína Cazuza.

## Por que refazer a própria conta

Um teste automático diz que o programa faz o que o autor quis. Ele não diz se o autor entendeu a fonte nem se
escreveu a fórmula certa. Para isso, a conta é feita duas vezes, em códigos separados: uma no
`asymptora/dados`, que alimenta o site, e outra aqui, escrita de novo desde as séries. Se as duas divergem, há
erro em pelo menos uma, e a automação para.

O segundo motivo é a escolha. Quase todo número depende de uma janela, de um peso ou de um campo da fonte. A
seção de sensibilidade de cada notebook muda essas escolhas uma a uma e diz o que se mantém. O que não se
mantém também é dito.

## O que cada notebook responde

| Notebook | Pergunta | O que resiste às mudanças | O que não resiste |
|---|---|---|---|
| [Preço](notebooks/preco.ipynb) | Como o PLD se formou, e quanto a solar e a eólica capturaram no Nordeste? | A solar capturou menos que a média nos 12 meses de 2026 | A vantagem da eólica, de 2,4% em 30 dias, muda de lado em janelas maiores |
| [Hidrologia](notebooks/hidrologia.ipynb) | O armazenamento está fora do normal para a data? | Está muito acima da mediana, com qualquer referência testada | "O maior para a data" vale para dez ou 15 anos, e não para 20 ou 26 |
| [Operação e rede](notebooks/operacao-e-rede.ipynb) | Quanta flexibilidade o sistema precisou, e o que limitou a geração eólica e solar? | O corte veio sobretudo de sobra de energia, pela classificação do ONS | A ordem dos submercados pela parcela cortada muda com a janela |
| [Distribuição](notebooks/distribuicao.ipynb) | A qualidade do fornecimento está dentro do limite regulado? | A média do Brasil cabe no limite, e 23,0% dos consumidores estavam em conjuntos que não cabiam em 2025 | A posição de cada estado depende do período |
| [SIN no dia](notebooks/sin-no-dia.ipynb) | O que aconteceu em 29/12/2026, e quão incomum foi? | O preço no piso nas 24 horas e o reservatório muito acima da mediana | A posição do corte, que a fonte ainda revisa |

Os números são da versão 1.1, com os dados de 30/12/2026. Preço não mudou desde a 1.0. Operação e rede e
Distribuição são de Janaína Cazuza; Preço e Hidrologia, de Higor Cazuza; SIN no dia, dos dois. São trabalhos
descritivos e exploratórios: nenhuma hipótese foi registrada antes de ver os dados, e nenhum deles afirma causa.

O motivo de cada escolha de método está em [`docs/metodologia.md`](docs/metodologia.md).

## Ler sem instalar nada

Os notebooks estão guardados com os resultados. O GitHub mostra texto, conta, figuras e tabelas ao abrir o
arquivo. Todos têm as mesmas nove seções: pergunta, leitura dos dados, checagem, fórmulas e cálculo, resultados,
comparação com o site, sensibilidade, limites, ambiente e referências.

## Refazer

Precisa de Python 3.12, git e internet na primeira vez, para baixar os dados.

```bash
git clone https://github.com/asymptora/metodos.git
cd metodos
python3.12 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
python executar.py
```

O comando executa todos os notebooks do zero, confere os resultados com os guardados e grava uma versão para
leitura em `html/`. Medido em 31/12/2026, em um notebook com 8 processadores lógicos e 13 GB de memória: 30
segundos para instalar e pouco mais de dois minutos para baixar os dados e executar tudo. O ambiente ocupa cerca
de 380 MB. Não precisa de placa de vídeo nem de cadastro.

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

## Registros

Um teste de hipótese só é confirmatório quando a pergunta, os dados e a regra foram escritos antes. O registro é depositado no Zenodo antes do primeiro dado, junto com o cálculo, e não muda depois.

| Registro | Pergunta | Responsável |
|---|---|---|
| [Revisão dos cortes](registros/revisao-dos-cortes.md) | A primeira publicação dos cortes subestima o valor consolidado? | Janaína Cazuza |

## Versões

Cada notebook vale para a versão dos dados escrita nele. Notebook publicado não muda em silêncio: uma mudança sai como versão nova deste repositório, `vN.N`, com o que mudou.

| Versão | Data | O que mudou |
|---|---|---|
| 1.0 | 31/12/2026 | Primeira publicação dos cinco notebooks |
| 1.1 | 01/01/2027 | Hidrologia compara a afluência em 365 dias, o período que o site mostra. SIN no dia compara o corte com os 30 dias anteriores e aceita versões novas de um dia. Operação e rede confere a faixa do corte e a da parcela cortada, e troca a hora de geração suspeita pela mediana da mesma hora nos três dias de cada lado. Distribuição separa o Distrito Federal dos 26 estados. Os dados são os mesmos da 1.0, e nenhum resultado do texto muda de valor; em Distribuição, a contagem passa a separar o Distrito Federal |

## Conferência pelo outro autor

Nenhum notebook entra na `main` sem que o outro autor o execute na própria máquina e revise o cálculo e o texto. É conferência interna, e não revisão por pares.

| Notebook | Versão | Quem refez | Data | Resultado |
|---|---|---|---|---|
| Preço | 1.0 | Janaína Cazuza | 30/12/2026 | No commit `f941715`, os números coincidem. No texto, pediu a fonte da diferença entre CMO e PLD e a contagem das horas fora do piso. |
| Hidrologia | 1.0 | Janaína Cazuza | 30/12/2026 | No commit `f941715`, os números coincidem. No texto, corrigiu a leitura da Figura 1 e pediu a fonte de uma frase, que saiu. |
| SIN no dia | 1.0 | Janaína Cazuza | 30/12/2026 | No commit `f941715`, os números coincidem. No texto, corrigiu as datas da seção 7.1. |
| Operação e rede | 1.0 | Higor Cazuza | 31/12/2026 | No commit `a53223b`, os números coincidem. No texto, pediu cinco ajustes, entre eles o teste dos três campos do corte em 365 dias. |
| Distribuição | 1.0 | Higor Cazuza | 31/12/2026 | No commit `a53223b`, os números coincidem. Sem ajuste no texto. Os itens do Prodist não foram conferidos no original. |
| Hidrologia | 1.1 | Janaína Cazuza | 01/01/2027 | No commit `1e5b298`, os números coincidem. Sem ajuste no texto. |
| SIN no dia | 1.1 | Janaína Cazuza | 01/01/2027 | No commit `1e5b298`, os números coincidem. Sem ajuste no texto. |
| Operação e rede | 1.1 | Higor Cazuza | 01/01/2027 | No commit `629ad96`, os números coincidem. |
| Distribuição | 1.1 | Higor Cazuza | 01/01/2027 | No commit `629ad96`, os números coincidem. Itens do Prodist conferidos no original, versão 14. |

## Onde está cada coisa

| Arquivo | O que faz |
|---|---|
| `notebooks/` | Os cinco notebooks, com os resultados |
| [`registros/`](registros/) | Hipóteses registradas antes do dado, com o cálculo |
| [`docs/metodologia.md`](docs/metodologia.md) | As escolhas de método e os motivos |
| `leitura.py` | Baixa uma versão exata dos dados e recusa arquivo mudado |
| `conferencia.py` | Compara com o site e com os números escritos no texto |
| `apresentacao.py` | Formato de números, tabelas e figuras |
| `executar.py` | Executa tudo do zero |
| `diario.py` | Repete a comparação, todo dia, com o que o site mostra |
| `testes/` | Testes da comparação, da leitura e da forma dos notebooks |

Nenhuma fórmula de indicador fica fora dos notebooks. Quem lê encontra a conta inteira na página que está lendo.

## Citar

O arquivo [`CITATION.cff`](CITATION.cff) traz a citação, com os dois autores. Cite a versão que usou.

## Licenças

O código é MIT (`LICENSE`). Textos e figuras são CC BY 4.0. Os dados do ONS e da CCEE mantêm a licença da fonte, Creative Commons Atribuição. Os da ANEEL, e as séries derivadas deles, seguem a Open Database License (ODbL) 1.0.

## Contribuir

Achou um erro na conta ou no texto? Abra uma [issue](https://github.com/asymptora/metodos/issues) com o notebook, a
seção e o que esperava. Para mudar código ou texto, valem as regras do
[CONTRIBUTING.md do asymptora/dados](https://github.com/asymptora/dados/blob/main/CONTRIBUTING.md).

Contato: contact@asymptora.com.

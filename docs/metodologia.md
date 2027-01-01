# Metodologia

As escolhas que valem para todos os notebooks, com o motivo de cada uma e o que ela não resolve. As fórmulas e as
escolhas próprias de cada pergunta estão no notebook dela.

## 1. A conta é feita duas vezes

- **O que fazemos.** O notebook não importa o cálculo do site. A fórmula é escrita de novo, desde a série. Um
  teste recusa o notebook que importe o pacote `indicadores`.
- **Por quê.** Quem confere usando o mesmo código repete o mesmo erro.
- **O que não resolve.** As duas contas partem das mesmas séries. Um erro da fonte que a coleta não marcou passa
  pelas duas. E os dois códigos são de autores que conversam: um engano de interpretação pode ser comum.

## 2. A versão dos dados é um commit inteiro

- **O que fazemos.** Cada notebook escreve os 40 caracteres do commit do `asymptora/dados`. O git confere o
  conteúdo pelo hash.
- **Por quê.** O ONS e a ANEEL mudam valores já publicados. "Dados de dezembro" não identifica um número; um
  commit, sim.
- **O que não resolve.** O notebook fica parado naquela versão. A
  [conferência diária](../README.md#conferência-diária-com-o-site) cobre o que muda depois.
- **As datas do SIN no dia.** O notebook refaz os dias fechados de 28/12/2026 em diante, com os dados do commit que o
  arquivo de cada dia declara (`commit_dos_dados`). Com outro commit, os valores diferem, porque a fonte os revisou.
  Nos dias de antes, o quadro de revisões do site tem menos de sete linhas, e a comparação para: o ONS só publica a
  energia final dos cortes desde 23/12/2026, e a primeira publicação de um dia anterior não foi vista com esse campo.
  A conferência diária usa sempre o último dia fechado, e isso não a afeta.

## 3. A tolerância é a do arredondamento

- **O que fazemos.** Uma diferença acima de 0,000001 contra o site para a execução.
- **Por quê.** O arquivo do site guarda seis casas. O arredondamento explica, no máximo, metade da última. Uma
  diferença maior tem outra causa, e uma tolerância folgada a esconderia.
- **Exceção.** O intervalo que sai de sorteio depende da ordem dos sorteios. Ele tem tolerância própria, escrita
  no notebook.

## 4. A comparação é com dias parecidos

- **O que fazemos.** A carga de uma terça é comparada com terças. O reservatório, com a mesma data de outros anos.
  O corte, com os 30 dias mais recentes.
- **Por quê.** Domingo tem menos carga que terça, e no Sudeste chove mais em dezembro que em julho. Comparar com a média geral
  mostraria o calendário, e não o que houve de diferente.
- **O que não resolve.** Feriado entra como o dia da semana em que cai. E o corte mais novo ainda não foi revisado,
  enquanto os outros 29 dias já foram.
- **Cuidado de leitura.** Uma faixa histórica diz onde os valores já estiveram. Ela não é intervalo de previsão.

## 5. A incerteza respeita a ordem dos dias

- **O que fazemos.** O intervalo de uma média sai de sorteios de blocos de dias seguidos, e não de dias soltos. Na
  rampa, o bloco é a semana.
- **Por quê.** Dias vizinhos se parecem. Sortear dias soltos trataria cada um como informação nova e daria um
  intervalo estreito demais. A ideia de reamostrar blocos é de Künsch (1989).
- **O que não resolve.** São 13 blocos por janela, e o intervalo é aproximado. O tamanho do bloco é escolha nossa,
  e cada notebook que usa a técnica mede o efeito de trocá-lo.

## 6. A soma vem antes da divisão

- **O que fazemos.** Parcela cortada, razão de captura, DEC de vários estados e afluência em porcentagem são soma
  dividida por soma.
- **Por quê.** A média das parcelas dá o mesmo peso a uma hora com muita geração e a uma com quase nenhuma. Ela
  responde a outra pergunta. Para a parcela cortada, é também a razão usada para comparar sistemas (Yasuda e
  outros, 2022).

## 7. O texto também é testado

- **O que fazemos.** Os números escritos no texto são conferidos com os calculados, a cada execução.
- **Por quê.** É fácil corrigir um número na tabela e esquecer o mesmo número na frase.
- **O que não resolve.** O teste confere o número, e não o que a frase conclui dele. Isso é da revisão pelo outro
  autor.

## 8. Exploratório é dito, e confirmatório é registrado antes

- **O que fazemos.** Os cinco notebooks são descritivos e exploratórios, e o cabeçalho diz. Um teste de hipótese
  só é chamado de confirmatório com a pergunta, a amostra, a regra e o cálculo depositados antes do primeiro dado.
- **Por quê.** Um padrão achado nos dados sempre parece forte nos mesmos dados. Registrar antes separa previsão de
  explicação feita depois (Nosek e outros, 2018).
- **Onde ver.** O primeiro é o da [revisão dos cortes](../registros/revisao-dos-cortes.md). Ele diz o que já se
  sabia antes do registro, o que torna o teste menos severo.

## 9. O outro autor confere

- **O que fazemos.** Nenhum notebook entra sem que o outro autor o execute na própria máquina e revise conta e
  texto. O que ele pediu fica no [README](../README.md#conferência-pelo-outro-autor).
- **O que isso não é.** Não é revisão por pares. Quem lê não deve dar a estes trabalhos o peso de um artigo
  avaliado por uma revista.

## O modelo do notebook

A forma se apoia nas regras de Rule e outros (2019) para notebooks de pesquisa: escrever para um leitor, registrar o
processo e não só o resultado, dividir o trabalho em células com uma ideia cada e fixar as dependências. O notebook é
guardado executado, do começo ao fim. Um teste confere as nove seções, a ordem de execução e a ausência de
erro guardado.

## Referências

- KÜNSCH, H. R. The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics*,
  v. 17, n. 3, p. 1217-1241, 1989. <https://doi.org/10.1214/aos/1176347265>. Lido só o resumo.
- NOSEK, B. A.; EBERSOLE, C. R.; DEHAVEN, A. C.; MELLOR, D. T. The preregistration revolution. *Proceedings of the
  National Academy of Sciences*, v. 115, n. 11, p. 2600-2606, 2018. <https://doi.org/10.1073/pnas.1708274114>
- RULE, A. e outros. Ten simple rules for writing and sharing computational analyses in Jupyter Notebooks. *PLOS
  Computational Biology*, v. 15, n. 7, e1007007, 2019. <https://doi.org/10.1371/journal.pcbi.1007007>
- YASUDA, Y. e outros. C-E (curtailment - Energy share) map: An objective and quantitative measure to evaluate wind
  and solar curtailment. *Renewable and Sustainable Energy Reviews*, v. 160, 112212, 2022.
  <https://doi.org/10.1016/j.rser.2022.112212>

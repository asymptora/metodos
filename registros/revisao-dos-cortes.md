# Registro: a primeira publicação dos cortes subestima o valor consolidado?

| | |
|---|---|
| **Responsável** | Janaína Cazuza |
| **Conferência** | Higor Cazuza, antes do depósito |
| **Natureza** | Confirmatório. A pergunta, os dados, a regra e o cálculo ficam escritos antes do primeiro dado |
| **Data que vale** | A do depósito no Zenodo, no horário de Brasília. O Zenodo mostra a hora em UTC, três horas à frente |
| **Cálculo** | [`revisao_dos_cortes.py`](revisao_dos_cortes.py), depositado junto |

## Pergunta

O ONS publica o corte de geração eólica e solar no dia seguinte ao da operação e depois muda o valor. A primeira publicação subestima o valor consolidado?

Quem usa o primeiro número precisa saber se ele erra sempre para o mesmo lado. Um erro sem direção pede cautela. Um erro sempre para baixo pede que o primeiro número seja lido como um mínimo provisório.

## Hipótese

O corte de um dia de operação, sete dias depois da primeira coleta, é maior do que o da primeira coleta.

## Dados

- **Fonte.** ONS, restrição de operação por constrained-off de usinas eólicas e fotovoltaicas, nas coletas do `asymptora/dados`. O arquivo é `revisoes/cortes-por-dia.csv`, que guarda cada valor que o corte de um dia já teve, com a hora da coleta.
- **Medida.** Energia não gerada final (`valor_final_mwh`), eólica mais solar, no SIN, em MWh por dia de operação. É a que os painéis mostram.
- **Amostra.** Os 30 dias de operação seguintes ao dia do depósito. O próprio dia do depósito e todos os anteriores ficam fora.
- **Primeira coleta.** A primeira em que a eólica e a solar daquele dia têm valor final. Precisa ocorrer até 48 horas depois do fim do dia de operação.
- **Dia sem primeira coleta nesse prazo.** Sai da amostra, e o dia seguinte ao último entra no lugar, até completar 30. Os dias que saírem são listados, com o motivo.
- **Valor consolidado.** O que vale na última coleta do sétimo dia do calendário depois da primeira. O nome é uma convenção deste teste: o ONS ainda pode mudar o valor depois.

## Regra de decisão

| Resultado | Conclusão |
|---|---|
| O valor subiu em 20 dias ou mais, dos 30 | A hipótese se sustenta |
| O valor subiu em 19 dias ou menos | A hipótese não se sustenta |

Dia com o mesmo valor conta como não subiu. Qualquer alta conta, na precisão do arquivo, de 0,001 MWh.

**De onde vem o 20.** Se subir e não subir fossem igualmente prováveis, e os dias fossem independentes, 20 ou mais em 30 ocorreria em 4,9% das vezes. Com 19, seriam 10,0%.

**O que o teste consegue ver.** Se a chance real de subir fosse de 80% por dia, o teste a perceberia em 97% das vezes. Com 70%, em 73%. Com 60%, em só 29%. Um resultado negativo não provaria que o valor não sobe.

## O que também será relatado, sem regra de decisão

1. A revisão de cada dia, em % do primeiro valor, com a mediana, a menor e a maior.
2. A contagem de altas na eólica e na solar, em separado.
3. A mesma contagem com a energia não gerada que não é a final (`valor_mwh`).
4. A contagem só com os dias em que a primeira coleta foi a das 13h, se houver dia com outra hora.

Nenhum desses itens muda a conclusão da regra.

## O que já conhecemos

O teste nasceu de dias que já vimos, e eles ficam fora da amostra. Na versão `a2027a2` do `asymptora/dados`, de 31/12/2026:

- **Os 11 dias acompanhados, de 19 a 29/12/2026, subiram todos.** A alta vai de 11,6% a 50,6%, do primeiro valor final ao mais recente.
- **De 19 a 21/12, a comparação é mais curta.** O valor final só passou a existir na coleta de 23/12, às 13h. O primeiro valor desses dias não é o do dia seguinte ao da operação.
- **De 24 a 29/12, os sete dias ainda não tinham passado.**
- **Em 23/12 o ONS republicou o histórico, desde outubro de 2021.** Parte da alta dos dias 19 a 22/12 pode vir dela.

Por isso, esperamos que a hipótese se sustente. O teste é menos severo do que um feito sem ver dado nenhum, como apontam Nosek e outros (2018) para dados já conhecidos. O que ele acrescenta é uma amostra nova, uma regra que não muda e a obrigação de publicar o resultado.

## O que pode enganar

- **Dias vizinhos parecidos.** Uma mesma correção do ONS costuma mudar vários dias. Os 30 dias valem então menos do que 30 dias independentes. Se a correlação entre dias vizinhos fosse de 0,3, a chance de 20 ou mais sem haver direção passaria de 4,9% para 11,3%. Com 0,5, para 17,2%. A correlação real não é conhecida, e será medida se houver altas e quedas.
- **Republicação geral.** Se uma coleta mudar mais de 31 dias de operação de uma vez, na eólica ou na solar, ela é relatada. O ONS publica um arquivo por mês, e os dias são a soma dos arquivos mudados. A contagem sai com e sem os dias em que ela ocorreu entre a primeira coleta e o sétimo dia. A regra vale para a contagem com todos.
- **Hora da primeira coleta.** Quanto mais tarde a primeira coleta, menor a revisão que sobra para ver. Uma falha da coleta reduz a revisão medida.
- **Os valores aparecem no site todos os dias.** Vamos ver o resultado se formar. A amostra não encurta nem se alonga por causa disso.
- **Uma época só.** São 30 dias do verão. O resultado não vale, sozinho, para outros meses.
- **Subestimar não é errar.** O teste mede para que lado o valor muda, e não por quê. Ele não diz se a causa é o envio de dados pelas usinas, a apuração do ONS ou outra.

## Se algo fugir do registro

A mudança é escrita, com a data, o motivo e o que já se sabia naquele momento. O resultado pela regra original sai junto. Se o ONS deixar de publicar o valor final antes do fim da amostra, o teste para, e o motivo é publicado.

## Quando e como sai o resultado

O cálculo é feito depois do sétimo dia do trigésimo dia da amostra. O outro autor o refaz sem usar este código. O resultado sai na página Pesquisa do site, com notebook e DOI, confirme ou não a hipótese.

## Refazer

```bash
python registros/revisao_dos_cortes.py caminho/do/asymptora-dados AAAA-MM-DD
```

A data é a do depósito. O programa recusa a conta enquanto a amostra não estiver completa.

## Referências

- NOSEK, B. A.; EBERSOLE, C. R.; DEHAVEN, A. C.; MELLOR, D. T. The preregistration revolution. *Proceedings of the National Academy of Sciences*, v. 115, n. 11, p. 2600-2606, 2018. <https://doi.org/10.1073/pnas.1708274114>
- ONS. *Restrição de operação por constrained-off de usinas eólicas e fotovoltaicas.* Portal de Dados Abertos do ONS. CC BY. <https://dados.ons.org.br>

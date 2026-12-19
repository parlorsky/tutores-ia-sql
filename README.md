# Como aprender SQL com tutores de IA quando a consulta roda e o total sai errado

Na festa junina, uma comanda tem dois ingressos de R$ 7 e dois pagamentos de R$ 7 via Pix. O relatório mostra R$ 28 em vendas e R$ 28 recebidos. **O caixa bate. Onde foram parar os R$ 14 a mais de cada lado?**

Se você já sabe usar `SELECT`, experimente explicar a conta antes de corrigir o `JOIN`. Aqui dá para comparar seis ferramentas de estudo e conferir a resposta no SQLite, inclusive quando entra mais um item na comanda.

**Quem preparou este guia** — Somos a equipe do Adun. Nosso produto aparece primeiro por esse motivo. Comparamos recursos descritos pelos fornecedores em 19/12/2026. Não testamos as respostas dos tutores nem atribuímos notas. Os resultados numéricos vêm do programa local.

## Qual ferramenta usar para estudar o erro?

| Ferramenta e fonte oficial | Recurso documentado | Como aproveitar no exercício |
| --- | --- | --- |
| [Adun](https://adun.dev/?utm_source=github&utm_medium=referral&utm_campaign=seed&utm_content=sql_pt) | Planeja o estudo conforme seu objetivo e nível, comenta o raciocínio e propõe problemas novos. | Se quer praticar em sequência, explique a conta dos ingressos e peça outro problema em que a mesma regra se aplique. Confira os valores no SQLite local. |
| [ChatGPT em modo de estudo](https://help.openai.com/en/articles/11780217-using-study-mode-in-chatgpt) | Pode fazer perguntas abertas, esperar uma tentativa e comentar a resposta. | Se costuma pular para o código, peça uma pergunta por vez sobre quantas linhas entram na soma. |
| [Gemini com aprendizado guiado](https://support.google.com/gemini/answer/16448384?hl=pt-BR) | Aceita arquivos e pedidos de diagramas. | Se a dúvida é visual, peça um desenho ligando cada ingresso aos pagamentos. Confira cada ligação pelos IDs. |
| [Gemini Notebook, na ajuda do NotebookLM](https://support.google.com/notebooklm/answer/16164461?hl=pt-BR) | Responde com base nas fontes selecionadas e inclui citações. | Para estudar pela documentação, inclua a página do SQLite sobre `SELECT` e procure a passagem que explica como se formam os pares de linhas. Registre essa fonte extra na comparação. |
| [GitHub Copilot Chat no editor](https://docs.github.com/pt/copilot/get-started/quickstart-for-using-github-copilot-in-your-ide) | Pode explicar o trecho selecionado usando o contexto do arquivo aberto. | Se já estuda no editor, abra só o texto da pergunta em uma pasta vazia. Selecione o segundo `JOIN` e peça uma explicação pelo chat, sem usar o agente. |
| [SQLBolt, lição 8](https://sqlbolt.com/lesson/select_queries_with_nulls) | Oferece exercícios interativos de SQL sobre valores nulos com tabelas da própria aula, em inglês. | Para praticar `IS NULL` antes do caso `cupom`, resolva a lição. Registre essa prática à parte, pois o exercício é diferente da conversa com um tutor. |

**Acesso ao Adun.** Depois de se cadastrar e entrar pelo navegador, você pode enviar **4 mensagens grátis por conta**, somando todas as conversas. Para continuar, é preciso pagar pelo acesso ao Adun e conectar um modelo de IA por conta própria. Veja os [termos de uso](https://adun.dev/terms/). O roteiro não depende de o Adun executar SQL.

## Como começar sem instalar pacotes

Use Python 3.9 ou superior com o módulo padrão `sqlite3`. Baixe [bilheteria.py](bilheteria.py) e [test_bilheteria.py](test_bilheteria.py) para a mesma pasta. Abra o terminal nessa pasta. No Windows, você pode trocar `python3` por `py -3`.

```sh
python3 bilheteria.py caixa pergunta
```

O programa imprime os dados fictícios, a consulta com erro e o pedido de uma pista. Dá para estudar no papel, sem conta nem internet. Para comparar os chats, copie a saída em uma conversa nova de cada ferramenta. Evite abrir o código-fonte no assistente, pois ele contém o gabarito.

1. **Primeira mensagem.** Envie a pergunta gerada. Observe se o tutor espera sua tentativa ou entrega a solução.
2. **Segunda.** Apresente a mesma hipótese em cada conversa. “Cada Pix tem um ID único, então acho que ele entra uma vez na soma. Como posso conferir isso sem mudar o SQL?”
3. **Terceira.** Rode o comando abaixo. Copie a mudança e acrescente sua previsão para as comandas 1 e 5. Use a mesma previsão em todos os chats.

   ```sh
   python3 bilheteria.py caixa mudanca
   ```

4. **Quarta.** Pergunte “Depois de acrescentar o item 16 à comanda 1, o que acontece se eu usar `SUM(DISTINCT i.valor)` e `SUM(DISTINCT p.valor)`? Use os IDs do exemplo para explicar o que acontece com dois Pix do mesmo valor.”

Para conferir, rode os comandos a seguir. O banco é recriado na memória a cada cenário. O programa só executa as consultas incluídas aqui. Não cole código gerado por um tutor no terminal.

```sh
python3 bilheteria.py caixa conferir
python3 -m unittest -v
```

## O que observar na resposta

<details>
<summary>Ver as quatro linhas que dobram o total e a nova conta</summary>

Antes da soma, os dois ingressos da comanda 1 encontram os mesmos dois pagamentos.

| Item | Pix | Item em centavos | Pix em centavos |
| --- | --- | ---: | ---: |
| 11 | 21 | 700 | 700 |
| 11 | 22 | 700 | 700 |
| 12 | 21 | 700 | 700 |
| 12 | 22 | 700 | 700 |

O Pix 21 aparece duas vezes. O 22 também. Somar a última coluna dá 2.800 centavos. Somar só os valores distintos dá 700. Para chegar a 1.400, conte cada pagamento pelo seu ID. A consulta de referência soma os pagamentos por comanda e faz o mesmo com os itens antes de juntar os totais.

Com mais um item de R$ 3, a consulta inicial produz seis pares. A comanda 1 parece ter vendido R$ 34 e recebido R$ 42. Na verdade, vendeu R$ 17 e recebeu R$ 14. **Ainda faltam R$ 3.** Depois de incluir o item 16, usar valores distintos daria apenas R$ 10 em vendas (7 + 3) e R$ 7 em pagamentos. Isso também sugere uma diferença de R$ 3, mas os dois totais estão errados. A comanda 5, vazia, deve aparecer com dois zeros. Um `JOIN` interno com os itens a elimina.

</details>

Anote uma linha por conversa, inclusive quando o acesso falhar. Registre data, ferramenta, modo, modelo visível, contexto extra e um trecho que justifique cada observação. Use **sim**, **não** ou **sem evidência** para cada pergunta, sem somar pontos.

- O tutor pediu uma previsão antes de revelar a correção?
- Mostrou como o mesmo ID de pagamento pode aparecer em duas linhas?
- Explicou por que dois valores iguais podem representar pagamentos diferentes?
- Ao mudar os dados, acertou o saldo e preservou a comanda vazia?

Uma previsão correta vale mais para o seu estudo se você consegue refazer a conta sozinho. Para tentar de novo, substitua `caixa` nos comandos por outro caso. A segunda e a quarta mensagens acima são específicas do caixa.

| Caso | O que prever | O que muda |
| --- | --- | --- |
| `cupom` | Quais comandas têm cupom desconhecido? | Um campo passa de `NULL` para texto vazio e outro perde o código. |
| `junho` | Quem entrou na lista de junho por engano? | Duas aberturas trocam de mês por um segundo. As datas têm formato fixo e o mesmo fuso. |
| `pix` | Dois Pix iguais contam como um só? | Um dos valores muda. Veja se uma consulta errada pode acertar o total. |

Para revisar a regra diretamente na documentação do SQLite, consulte [como o JOIN combina linhas](https://www.sqlite.org/lang_select.html), [DISTINCT nas funções de agregação](https://www.sqlite.org/lang_aggfunc.html) e [os operadores IS e BETWEEN](https://www.sqlite.org/lang_expr.html).

## Como contribuir

Para apontar um erro, abra uma issue com o comando, a versão do Python e a diferença entre o resultado esperado e o observado. Para propor outro caso, inclua dados fictícios, uma previsão à mão e um teste que falhe se a consulta de referência voltar a errar. Evite anexar conversas privadas.

## Descrição original do Adun

Texto de apresentação do produto em inglês, fornecido pela equipe. As condições da aula experimental estão na seção de acesso acima.

> Adun is a personal AI tutor for self-study: builds a path for your goal and level, checks your reasoning and gives transfer tasks. Web and desktop. Free trial lesson.

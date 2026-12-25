# Temas e contexto bíblico

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Fontes e exemplos](#fontes-e-exemplos) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Versão **0.1.0** — filtre referências temáticas e veja o peso das passagens centrais e de apoio.

## Mapa de arquitetura

<!-- mapa-arquitetura: referencia-2026-12-17 -->

O programa consulta referências cadastradas em um arquivo local. A busca temática separa passagens centrais e de apoio; o catálogo conta referências por tema.

```mermaid
flowchart TD
  subgraph APP["Componentes do projeto"]
    I("Referências de demonstração<br/>exemplo.json")
    C("CLI, leitura limitada e validação<br/>app.py · main")
    B("Busca e filtros por tema<br/>app.py · run")
    T("Catálogo temático<br/>app.py · catalogo")
    E("Exportação tabular protegida<br/>relatorio_csv.py")
    J("Resumo ou detalhe JSON<br/>app.py · main")
    I -->|"fornece referências e contexto"| C
    C -->|"filtra temas e papéis"| B
    C -->|"consulta contagens"| T
    B -->|"exporta as passagens"| E
    T -->|"exporta o catálogo"| E
    C -->|"imprime a seleção pedida"| J
  end
  classDef card fill:#f1f3ff,stroke:#8b80ad,color:#222440;
  class I,C,B,T,E,J card;
  style APP fill:#e4e8fb,stroke:#9b8cba,color:#232642;
```

Código e dados: [`exemplo.json`](exemplo.json) · [`app.py`](app.py) · [`relatorio_csv.py`](relatorio_csv.py).

## Rodar

Use Python 3.10 ou mais recente, sem dependências externas. Execute os comandos na raiz do clone; o primeiro imprime em JSON as duas referências de união do exemplo (uma central e uma de apoio).

```bash
python app.py exemplo.json
python -m unittest -v
```

## Uso

Registre referências com os temas e o contexto imediato. Marque a função como `central` ou `apoio`. A busca é exata por tema e aceita diferenças de acentuação e caixa.

Para cruzar temas, acrescente ao objeto JSON um campo opcional como `"temas_adicionais": ["esperança", "perdão"]`. A passagem precisa conter o tema principal e **todos** os adicionais. O filtro vale tanto para JSON quanto para CSV. Omitir o campo ou usar `[]` mantém a busca por um único tema.

Para experimentar filtros sem editar o arquivo, use `--tema` para escolher
o tema principal e repita `--com-tema` para exigir outros temas:

```bash
python app.py exemplo.json --tema "união" --com-tema "oração" --csv
```

Cada opção substitui apenas seu campo correspondente no JSON. Se usar
`--com-tema`, a lista informada no comando substitui toda a lista do arquivo.
Para exportar só referências centrais, acrescente `--papel central`.
Use `--papel apoio` para selecionar as referências de apoio. O JSON mantém
os dois campos, deixa a lista excluída vazia e conta apenas a seleção em
`total`. O CSV mantém o cabeçalho mesmo quando não houver resultados.
Esses filtros também funcionam com `-` como entrada e não se combinam com
`--catalogo`.

Para tirar referências sobre outro assunto, use `--sem-tema`. Por exemplo:
`python app.py exemplo.json --tema união --sem-tema oração --csv`.
Repita a opção para excluir qualquer um dos temas informados. A comparação
ignora acentos e caixa, e não altera o arquivo. A exclusão se combina com
os filtros de seleção, mas não com os modos de catálogo.
Veja os [critérios do filtro](docs/specs/temas-excluidos.md).

## Resumo para compartilhar

Use `--resumo` para mostrar apenas quantidades após aplicar os filtros, sem
imprimir temas, referências ou contextos:

```bash
python app.py exemplo.json --resumo --com-tema oração
```

O exemplo retorna `{"central": 0, "apoio": 1, "total": 1}`. Se não houver
resultados, as três contagens são zero. O resumo é JSON, aceita os filtros
de busca (inclusive `--papel`) e não combina com CSV ou catálogo.

## Fontes e exemplos

Os exemplos incluem referências bíblicas, perguntas e anotações de demonstração. Consulte o texto e o contexto em uma [tradução publicada pela Sociedade Bíblica do Brasil](https://www.sbb.org.br/traducoes-da-biblia). Para aprofundar, o catálogo da [Nova Bíblia de Estudo Almeida](https://www.sbb.org.br/nova-almeida/biblias-de-estudo/biblia-de-estudo-almeida) e o do [Comentário Bíblico Pentecostal do Novo Testamento, CPAD](https://www.cpad.com.br/comentario-biblico-pentecostal-novo-testamento-/p) ajudam a identificar edições. Registre as páginas verificadas na sua própria consulta.

## Exportação para planilha

Use `python app.py exemplo.json --csv > relatorio.csv` para exportar as passagens centrais e de apoio. O CSV usa ponto e vírgula, conserva a ordem do relatório e inclui o cabeçalho mesmo quando a seleção está vazia. O JSON continua sendo a saída padrão.

Também é possível encadear a ferramenta com outro comando usando `-` como entrada. Exemplo em um terminal Bash:

```bash
cat exemplo.json | python app.py -
```

## Catálogo de temas

Use `python app.py exemplo.json --catalogo` para listar todos os temas
em ordem alfabética, com contagens de passagens centrais, de apoio e totais.
O modo não exige o campo `tema`. Variações como “oração” e “ORACAO”
são agrupadas, e cada passagem conta uma vez por tema.

Para levar as contagens do catálogo a uma planilha, use
`python app.py exemplo.json --catalogo-csv > temas.csv`. É um formato separado
do CSV de passagens. Veja o [contrato](docs/specs/catalogo-csv.md).

Para encontrar temas com material para desenvolver, use, por exemplo,
`python app.py exemplo.json --catalogo --min-passagens 2`.
O mínimo inclui passagens centrais e de apoio e também funciona com
`--catalogo-csv`. Para trazer primeiro os temas com mais passagens,
acrescente `--ordem-total` em qualquer modo de catálogo, com ou sem mínimo.
Empates seguem a ordem alfabética normalizada do catálogo, que também
continua sendo o padrão quando a opção não é usada.

## Código e roteiro de estudo

Como testar que uma referência de apoio contribui para o tema sem substituir a passagem central? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

Mantido por [João Junior](https://github.com/juniordev830).

## Integridade, privacidade e distribuição

A entrada aceita JSON UTF-8 com até 1.000.000 de bytes (inclusive), por
arquivo regular ou stdin. Arquivos especiais e links simbólicos finais
são recusados; a leitura verifica novamente o tipo após abertura. Use
diretórios privados de confiança: não há garantia contra substituição
hostil de diretórios ancestrais. Chaves JSON repetidas e falhas de abertura
são reportadas sem incluir chaves ou caminhos fornecidos. Os campos
textuais validam Unicode, recusam controles C0/C1 (exceto LF e tabulação)
e normalizam CRLF em LF. O CSV neutraliza marcadores de fórmula também
após BOM e espaços Unicode, inclusive variantes de largura inteira;
importadores variam, portanto importe campos não confiáveis como texto.

O programa é local, somente leitura e não publica resultados nem consulta
fontes externas. Para obter saída sem contexto pessoal use o resumo,
mantenha arquivos em diretórios privados e escolha um novo destino ao
redirecionar a saída no terminal. Não há criptografia ou sanitização HTML.

Com Python 3.10+:

```bash
python tools/package_source.py
python tools/verify_source.py
python tools/benchmark.py
```

O ZIP contém apenas fontes, documentação, testes e exemplos existentes
explicitamente listados. O verificador compara duas gerações, confirma
a integridade e executa a suíte e comandos reais na extração temporária.
Destinos existentes não são sobrescritos. Para reverter, execute o
commit anterior em outro checkout, preservando as entradas originais.

Medição local de domínio em Python 3.12.16, Linux, dados sintéticos,
uma execução de aquecimento e mediana de três medições (ms), sem I/O:

| Referências | Seleção | Catálogo |
|---:|---:|---:|
| 10 | 0,091 | 0,069 |
| 1.000 | 9,119 | 6,974 |
| 5.000 | 44,080 | 35,357 |

Não é um teste de carga ou garantia de desempenho. Não há licença
autoral declarada, portanto o pacote é destinado à validação privada
pelo mantenedor, não à redistribuição comercial. Consulte o
[histórico](CHANGELOG.md).

# Excluir temas da consulta

Quem está preparando um estudo pode excluir referências que entram em outro
assunto, sem editar o catálogo de passagens.

## Aceitação

- Cada opção `--sem-tema TEMA` exclui passagens que contenham esse tema.
  Repetir a opção exclui quando **qualquer** tema informado estiver presente.
- O filtro é exato e ignora acentos, caixa e espaços externos, igual à busca
  positiva. Token vazio é inválido.
- Combina com tema principal, temas adicionais, papel e modo CSV. Se um tema
  for exigido e excluído, o resultado é vazio, não parcial nem erro.
- Não combina com `--catalogo` ou `--catalogo-csv`. Sem `--sem-tema`, não muda
  as consultas atuais nem os formatos de saída.

Verificação: `python -m unittest -v test_temas_excluidos`.

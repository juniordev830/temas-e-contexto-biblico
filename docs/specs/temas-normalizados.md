# Recusar temas sem chave de comparação

- Tema principal, temas adicionais, exclusões e rótulos de cada passagem
  devem manter algum conteúdo após a normalização usada pela busca.
- Se restarem só espaços ou nada, a CLI termina com código 2, stderr com
  o campo afetado sem ecoar o valor e stdout vazio, em JSON e CSV.
- A consulta e o catálogo validam os rótulos antes de produzir resultados.
  Números, símbolos e termos acentuados válidos continuam aceitos e
  mantêm a comparação, os rótulos exibidos e os formatos anteriores.

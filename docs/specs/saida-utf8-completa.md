# Rejeitar texto incompleto antes de montar a saída

- A consulta valida o tema principal, os filtros/temas usados na seleção e os textos das passagens selecionadas. O catálogo valida os rótulos que enumera.
- Um caractere Unicode incompleto nos campos processados encerra com código 2, sem imprimir parte de JSON ou CSV, sem revelar o valor e sem traceback.
- Texto Unicode completo, a ordem, a codificação UTF-8 e o formato dos resultados válidos são preservados. Atributos que o modo não usa continuam ignorados.

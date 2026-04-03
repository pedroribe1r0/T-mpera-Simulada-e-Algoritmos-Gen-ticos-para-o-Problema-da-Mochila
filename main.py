from itertools import product
from mochila import Mochila, Item
from tempera_simulada import tempera_simulada


def valor_total(itens, solucao):
    return sum(item.valor for item, pega in zip(itens, solucao) if pega)


def peso_total(itens, solucao):
    return sum(item.peso for item, pega in zip(itens, solucao) if pega)


def forca_bruta_mochila(itens, capacidade):
    melhor_solucao = None
    melhor_valor = -1
    melhor_peso = 0

    n = len(itens)

    for solucao in product([0, 1], repeat=n):
        peso = peso_total(itens, solucao)
        valor = valor_total(itens, solucao)

        if peso <= capacidade and valor > melhor_valor:
            melhor_valor = valor
            melhor_peso = peso
            melhor_solucao = list(solucao)

    return melhor_solucao, melhor_valor, melhor_peso


def main():
    itens = [
        Item(1, 10),
        Item(5, 25),
        Item(3, 10),
        Item(20, 15),
        Item(3, 5),
        Item(2, 9),
        Item(20, 5),
        Item(3, 4),
        Item(5, 30),
        Item(30, 80),
        Item(1, 10),
        Item(5, 25),
        Item(3, 10),
        Item(20, 15),
        Item(3, 5),
        Item(2, 9),
        Item(20, 5),
        Item(3, 4),
        Item(5, 30),
        Item(30, 80),
    ]

    capacidade = 50

    # Solução ótima real
    sol_otima, val_otimo, peso_otimo = forca_bruta_mochila(itens, capacidade)

    print("=== SOLUÇÃO ÓTIMA (força bruta) ===")
    print("Solução:", sol_otima)
    print("Valor:", val_otimo)
    print("Peso :", peso_otimo)
    print()

    # Teste da têmpera simulada várias vezes
    total_execucoes = 30
    melhores_valores = []
    acertos_otimo = 0

    print("=== TÊMPERA SIMULADA ===")
    for i in range(total_execucoes):
        mochila_teste = Mochila(itens, capacidade, [0] * len(itens))

        resultado = tempera_simulada(
            mochila_teste,
            100,      
            0.001,    
            1000,    
            0.99     
        )

        solucao, valor, peso = resultado

        melhores_valores.append(valor)

        if valor == val_otimo and peso <= capacidade:
            acertos_otimo += 1

        print(f"Execução {i+1:02d}: solução={solucao}, valor={valor}, peso={peso}")

    print()
    print("=== RESUMO ===")
    print("Melhor valor encontrado:", max(melhores_valores))
    print("Pior valor encontrado  :", min(melhores_valores))
    print("Média dos valores      :", sum(melhores_valores) / len(melhores_valores))
    print(f"Acertos do ótimo       : {acertos_otimo}/{total_execucoes}")
    print(f"Taxa de acerto         : {100 * acertos_otimo / total_execucoes:.2f}%")
    print("Valor ótimo esperado   :", val_otimo)


if __name__ == '__main__':
    main()
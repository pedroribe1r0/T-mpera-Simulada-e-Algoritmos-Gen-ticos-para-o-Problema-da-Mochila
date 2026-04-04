from itertools import product
from statistics import mean, median, stdev
from time import perf_counter
import tracemalloc
import matplotlib.pyplot as plt

from mochila import Mochila, Item
from tempera_simulada import tempera_simulada
from genetico import algoritmo_genetico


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


def medir_execucao(func, *args):
    tracemalloc.start()
    inicio = perf_counter()
    resultado = func(*args)
    fim = perf_counter()
    memoria_atual, memoria_pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return resultado, (fim - inicio), memoria_pico / 1024


def historico_para_valores(itens, historico):
    valores = []
    for solucao in historico:
        valores.append(valor_total(itens, solucao))
    return valores


def ajustar_historicos(historicos):
    tamanho_max = max(len(h) for h in historicos if len(h) > 0)
    ajustados = []

    for h in historicos:
        if len(h) == 0:
            ajustados.append([0] * tamanho_max)
        elif len(h) < tamanho_max:
            ajustados.append(h + [h[-1]] * (tamanho_max - len(h)))
        else:
            ajustados.append(h)

    return ajustados


def media_historicos(historicos):
    ajustados = ajustar_historicos(historicos)
    medias = []

    for i in range(len(ajustados[0])):
        medias.append(mean(h[i] for h in ajustados))

    return medias


def executar_tempera_varias_vezes(itens, capacidade, n_execucoes):
    resultados = []

    for i in range(n_execucoes):
        mochila = Mochila(itens, capacidade, [0] * len(itens))

        resultado, tempo, memoria = medir_execucao(
            tempera_simulada,
            mochila,
            100,
            0.001,
            1000,
            0.99
        )

        (solucao, valor, peso), historico = resultado
        historico_valores = historico_para_valores(itens, historico)

        resultados.append({
            "execucao": i + 1,
            "solucao": solucao,
            "valor": valor,
            "peso": peso,
            "tempo": tempo,
            "memoria": memoria,
            "historico": historico_valores
        })

    return resultados


def executar_genetico_varias_vezes(itens, capacidade, n_execucoes):
    resultados = []

    for i in range(n_execucoes):
        mochila = Mochila(itens, capacidade, [0] * len(itens))

        resultado, tempo, memoria = medir_execucao(
            algoritmo_genetico,
            mochila,
            50,
            200,
            0.02,
            0.8
        )

        (solucao, valor, peso), historico = resultado
        historico_valores = historico_para_valores(itens, historico)

        resultados.append({
            "execucao": i + 1,
            "solucao": solucao,
            "valor": valor,
            "peso": peso,
            "tempo": tempo,
            "memoria": memoria,
            "historico": historico_valores
        })

    return resultados


def imprimir_resumo(nome, resultados, valor_otimo=None):
    valores = [r["valor"] for r in resultados]
    tempos = [r["tempo"] for r in resultados]
    memorias = [r["memoria"] for r in resultados]

    print(f"\n=== {nome.upper()} ===")
    print(f"Melhor valor           : {max(valores)}")
    print(f"Pior valor             : {min(valores)}")
    print(f"Média                  : {mean(valores):.2f}")
    print(f"Mediana                : {median(valores):.2f}")
    print(f"Desvio padrão          : {stdev(valores):.2f}" if len(valores) > 1 else "Desvio padrão          : 0.00")
    print(f"Tempo médio (s)        : {mean(tempos):.6f}")
    print(f"Memória média (KB)     : {mean(memorias):.2f}")

    if valor_otimo is not None:
        acertos = sum(1 for v in valores if v == valor_otimo)
        gap_medio = mean(((valor_otimo - v) / valor_otimo) * 100 for v in valores)
        print(f"Acertos do ótimo       : {acertos}/{len(valores)}")
        print(f"Taxa de acerto (%)     : {100 * acertos / len(valores):.2f}")
        print(f"Gap médio (%)          : {gap_medio:.2f}")


def plotar_convergencia(resultados_ts, resultados_ag, titulo):
    historicos_ts = [r["historico"] for r in resultados_ts]
    historicos_ag = [r["historico"] for r in resultados_ag]

    media_ts = media_historicos(historicos_ts)
    media_ag = media_historicos(historicos_ag)

    plt.figure(figsize=(10, 6))
    plt.plot(media_ts, label="Têmpera Simulada")
    plt.plot(media_ag, label="Algoritmo Genético")
    plt.xlabel("Iterações / Gerações")
    plt.ylabel("Valor da solução")
    plt.title(titulo)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def plotar_boxplot(resultados_ts, resultados_ag, titulo):
    valores_ts = [r["valor"] for r in resultados_ts]
    valores_ag = [r["valor"] for r in resultados_ag]

    plt.figure(figsize=(8, 5))
    plt.boxplot([valores_ts, valores_ag], tick_labels=["TS", "AG"])
    plt.ylabel("Valor final")
    plt.title(titulo)
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def imprimir_comparacao(resultados_ts, resultados_ag, valor_otimo=None):
    media_ts = mean(r["valor"] for r in resultados_ts)
    media_ag = mean(r["valor"] for r in resultados_ag)

    tempo_ts = mean(r["tempo"] for r in resultados_ts)
    tempo_ag = mean(r["tempo"] for r in resultados_ag)

    memoria_ts = mean(r["memoria"] for r in resultados_ts)
    memoria_ag = mean(r["memoria"] for r in resultados_ag)

    print("\n=== COMPARAÇÃO FINAL ===")
    print(f"Média TS               : {media_ts:.2f}")
    print(f"Média AG               : {media_ag:.2f}")
    print(f"Tempo médio TS (s)     : {tempo_ts:.6f}")
    print(f"Tempo médio AG (s)     : {tempo_ag:.6f}")
    print(f"Memória média TS (KB)  : {memoria_ts:.2f}")
    print(f"Memória média AG (KB)  : {memoria_ag:.2f}")

    if valor_otimo is not None:
        gap_ts = mean(((valor_otimo - r['valor']) / valor_otimo) * 100 for r in resultados_ts)
        gap_ag = mean(((valor_otimo - r['valor']) / valor_otimo) * 100 for r in resultados_ag)
        print(f"Gap médio TS (%)       : {gap_ts:.2f}")
        print(f"Gap médio AG (%)       : {gap_ag:.2f}")


def instancia_pequena():
    itens = [
        Item(2, 12),
        Item(1, 10),
        Item(3, 20),
        Item(2, 15),
        Item(4, 25),
    ]
    capacidade = 7
    return itens, capacidade


def instancia_grande():
    itens = [
        Item(2, 6), Item(5, 9), Item(4, 7), Item(7, 13), Item(1, 4),
        Item(6, 12), Item(3, 8), Item(8, 15), Item(9, 17), Item(5, 10),
        Item(2, 5), Item(4, 11), Item(6, 14), Item(3, 7), Item(7, 16),
        Item(1, 3), Item(9, 20), Item(8, 18), Item(5, 12), Item(4, 9),
        Item(3, 6), Item(10, 24), Item(11, 27), Item(2, 4), Item(6, 13),
        Item(7, 15), Item(12, 28), Item(5, 11), Item(4, 10), Item(3, 5),
    ]
    capacidade = 80
    return itens, capacidade


def teste_pequeno():
    itens, capacidade = instancia_pequena()

    print("\n=== TESTE PEQUENO ===")
    print("Número de itens:", len(itens))
    print("Capacidade:", capacidade)

    sol_otima, val_otimo, peso_otimo = forca_bruta_mochila(itens, capacidade)

    print("\n=== SOLUÇÃO ÓTIMA (FORÇA BRUTA) ===")
    print("Solução:", sol_otima)
    print("Valor:", val_otimo)
    print("Peso :", peso_otimo)

    resultados_ts = executar_tempera_varias_vezes(itens, capacidade, 30)
    resultados_ag = executar_genetico_varias_vezes(itens, capacidade, 30)

    imprimir_resumo("Têmpera Simulada", resultados_ts, val_otimo)
    imprimir_resumo("Algoritmo Genético", resultados_ag, val_otimo)
    imprimir_comparacao(resultados_ts, resultados_ag, val_otimo)

    plotar_convergencia(resultados_ts, resultados_ag, "Convergência Média - Instância Pequena")
    plotar_boxplot(resultados_ts, resultados_ag, "Distribuição dos Valores Finais - Instância Pequena")


def teste_grande():
    itens, capacidade = instancia_grande()

    print("\n=== TESTE GRANDE ===")
    print("Número de itens:", len(itens))
    print("Capacidade:", capacidade)
    print("Força bruta não será executada.")

    resultados_ts = executar_tempera_varias_vezes(itens, capacidade, 30)
    resultados_ag = executar_genetico_varias_vezes(itens, capacidade, 30)

    imprimir_resumo("Têmpera Simulada", resultados_ts)
    imprimir_resumo("Algoritmo Genético", resultados_ag)
    imprimir_comparacao(resultados_ts, resultados_ag)

    plotar_convergencia(resultados_ts, resultados_ag, "Convergência Média - Instância Grande")
    plotar_boxplot(resultados_ts, resultados_ag, "Distribuição dos Valores Finais - Instância Grande")


def main():
    while True:
        print("\n======================================")
        print(" COMPARADOR DE ALGORITMOS - MOCHILA ")
        print("======================================")
        print("1 - Teste pequeno (com força bruta)")
        print("2 - Teste grande (sem força bruta)")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            teste_pequeno()
        elif opcao == "2":
            teste_grande()
        elif opcao == "0":
            print("Encerrando programa.")
            break
        else:
            print("Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main()
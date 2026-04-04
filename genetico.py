import random as rnd
import numpy as np
from mochila import Mochila

def algoritmo_genetico(mochila: Mochila, tam_populacao: int, n_geracoes: int, taxa_mutacao: float, taxa_crossover: float):
    
    historico = []

    # inicialização da populacao, baseada na modelagem de vetores binários
    populacao = []
    for _ in range(tam_populacao):
        individuo = [rnd.randint(0, 1) for _ in range(mochila.n)]
        populacao.append(individuo)

    melhor_solucao_global = None
    melhor_aptidao_global = -float('inf') # inicializa com o pior valor possível para garantir que qualquer solução viável seja melhor

    for geracao in range(n_geracoes):
        nova_populacao = []

        # avaliação e seleção,torneio de 3 indivíduos
        def torneio(pop):
            # Seleciona 3 candidatos aleatórios e retorna o com melhor aptidão
            selecionados = rnd.sample(pop, 3)
            return max(selecionados, key=lambda ind: mochila.aval_aptidao(ind))

        # processo evolutivo
        while len(nova_populacao) < tam_populacao:
            pai1 = torneio(populacao)
            pai2 = torneio(populacao)

            # crossover de um ponto
            if rnd.random() < taxa_crossover:
                ponto = rnd.randint(1, mochila.n - 1)
                filho1 = pai1[:ponto] + pai2[ponto:]
                filho2 = pai2[:ponto] + pai1[ponto:]
            else:
                filho1, filho2 = pai1.copy(), pai2.copy()

            # mutação (inversão de bit)
            for filho in [filho1, filho2]:
                for i in range(mochila.n):
                    if rnd.random() < taxa_mutacao:
                        filho[i] = 1 - filho[i]  # bit-flip (0->1 ou 1->0)
                
                nova_populacao.append(filho)

        # atualiza a população para a próxima geração
        populacao = nova_populacao[:tam_populacao]

        # rastreamento da melhor solução
        for ind in populacao:
            aptidao_atual = mochila.aval_aptidao(ind)
            # verifica se é viável e se supera a melhor global
            if mochila.verificar_solucao(ind) and aptidao_atual > melhor_aptidao_global:
                melhor_aptidao_global = aptidao_atual
                melhor_solucao_global = ind.copy()

        if melhor_solucao_global is not None:
            historico.append(melhor_solucao_global.copy())

    if melhor_solucao_global is None:
        return None

    return ((melhor_solucao_global, 
            mochila.calc_valor(melhor_solucao_global), 
            mochila.calc_peso(melhor_solucao_global)), historico)
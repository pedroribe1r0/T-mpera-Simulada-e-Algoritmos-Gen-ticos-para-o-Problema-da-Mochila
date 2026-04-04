from mochila import Mochila
import numpy as np
import random as rnd

def tempera_simulada(mochila: Mochila, t_inicial: float, t_minima: float, max_aval: int, coef_resfriamento: float):
    if t_inicial <= 0 or t_minima <= 0:
        return None
    
    historico = []
    n_avaliacoes = 0
    temperatura = t_inicial

    solucao_atual = mochila.s_inicial.copy()
    melhor_solucao = None

    if mochila.verificar_solucao(mochila.s_inicial):
        melhor_solucao = mochila.s_inicial

    while n_avaliacoes < max_aval and temperatura > t_minima:
        #escolhe um vizinho aleatorio para atuar
        i = rnd.randrange(0, mochila.n)
        aux_sol = solucao_atual.copy()

        #atua
        if aux_sol[i] == 0: 
            aux_sol[i] = 1
        else: 
            aux_sol[i] = 0
        
        #calcula se o estado novo e melhor que o atual
        valor_novo = mochila.aval_aptidao(aux_sol)
        delta = valor_novo - mochila.aval_aptidao(solucao_atual)
        n_avaliacoes += 1

        #se for melhor, aceita instantaneamente
        if delta >= 0:
            historico.append(aux_sol.copy())
            solucao_atual = aux_sol
            if valor_novo > mochila.aval_aptidao(melhor_solucao) and mochila.verificar_solucao(aux_sol):
                melhor_solucao = aux_sol
        
        #se nao, aceita com uma probabilidade
        else:
            p = np.exp(delta / temperatura)
            if rnd.random() < p:
                historico.append(aux_sol.copy())
                solucao_atual = aux_sol
        
        temperatura *= coef_resfriamento

    #retorna a melhor solucao encontrada e sua otimidade
    return (melhor_solucao, mochila.calc_valor(melhor_solucao), mochila.calc_peso(melhor_solucao)), historico
class Item:
    def __init__(self, peso, valor):
        self.peso = peso
        self.valor = valor

class Mochila:
    def __init__(self, itens: list[Item], capacidade: int, s_inicial: list[int]):
        self.itens = itens
        self.capacidade = capacidade
        self.n = len(itens)
        self.alpha = max(item.valor / item.peso for item in itens)
        self.s_inicial = s_inicial

    def calc_peso(self, solucao: list[int]):
        if not(solucao): return None
        return sum(solucao[i] * self.itens[i].peso for i in range(self.n))
    
    def calc_valor(self, solucao: list[int]):
        if not(solucao): return None
        return sum(solucao[i] * self.itens[i].valor for i in range(self.n))
    
    def calc_penalidade(self, peso: int):
        return self.alpha * (peso - self.capacidade)

    def verificar_solucao(self, solucao: list[int]):
        if not(solucao): return None

        peso = self.calc_peso(solucao)
        return peso <= self.capacidade
    
    #funcao de aptidao(fitness)
    def aval_aptidao(self, solucao: list[int]):
        if not(solucao): return None

        valor = self.calc_valor(solucao)
        if(self.verificar_solucao(solucao)):
            return valor
        
        return valor - self.calc_penalidade(self.calc_peso(solucao))
        
        
        
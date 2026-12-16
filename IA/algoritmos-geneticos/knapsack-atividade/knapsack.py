import random
import statistics

# PROBLEMA DA MOCHILA (KNAPSACK 0/1)
# Escolher quais itens levar para obter o MAIOR valor possível,
# sem que o peso total ultrapasse a capacidade da mochila.

# DADOS DO PROBLEMA

# cada item é (peso, valor)
ITENS = [
    (12, 24), (7, 13), (11, 23), (8, 15), (9, 16), (6, 14),
    (15, 28), (14, 29), (5, 9), (13, 25), (10, 21), (4, 7),
    (16, 33), (3, 8), (18, 34), (17, 35), (2, 3), (19, 37),
    (20, 41), (6, 11), (9, 19), (12, 22), (8, 17), (14, 26),
    (11, 20), (7, 15), (15, 31), (5, 12), (13, 27), (10, 18)
]

CAPACIDADE = 150

# PARÂMETROS
TAM_INDIVIDUO = len(ITENS)   # um gene para cada item
TAM_POPULACAO = 50
N_PAIS = 40                  # pais selecionados = filhos gerados
N_ELITE = 10                 # melhores que passam direto para a próxima geração
MAX_GERACOES = 100           # critério de encerramento
N_EXECUCOES = 100            # execuções de cada experimento

# único parâmetro que muda entre os dois experimentos
TAXA_MUTACAO_EXP1 = 0.10
TAXA_MUTACAO_EXP2 = 0.50

SEMENTE = 42                 # faz os resultados se repetirem a cada execução

# FUNÇÕES

def calcular_peso(individuo):
    peso = 0
    for i in range(len(individuo)):
        if individuo[i] == 1:
            peso = peso + ITENS[i][0]
    return peso

def calcular_valor(individuo):
    valor = 0
    for i in range(len(individuo)):
        if individuo[i] == 1:
            valor = valor + ITENS[i][1]
    return valor

def fitness(individuo):
    # solução inválida: passou da capacidade da mochila
    if calcular_peso(individuo) > CAPACIDADE:
        return 0

    return calcular_valor(individuo) #queremos maximizar o fitness!

def gerar_populacao(tamanho):
    populacao = []
    for _ in range(tamanho):
        # 1 = leva o item, 0 = não leva
        individuo = [random.randint(0, 1) for _ in range(TAM_INDIVIDUO)]
        populacao.append(individuo)
    return populacao

def avaliar_populacao(populacao):
    lista_dos_fitness = []
    for i in range(len(populacao)):
        lista_dos_fitness.append(fitness(populacao[i]))
    return lista_dos_fitness

def selecao(populacao):
    # torneio: sorteia dois indivíduos e o melhor vira pai
    selecionados = []

    for _ in range(N_PAIS):
        individuo1 = random.choice(populacao)
        individuo2 = random.choice(populacao)

        if fitness(individuo1) >= fitness(individuo2):
            selecionados.append(individuo1)
        else:
            selecionados.append(individuo2)

    return selecionados

def cruzamento(pais):
    # um ponto de corte, no meio do indivíduo
    filhos = []
    ponto_corte = TAM_INDIVIDUO // 2

    for i in range(0, len(pais), 2):
        pai1 = pais[i]
        pai2 = pais[i+1]

        filho1 = pai1[:ponto_corte] + pai2[ponto_corte:]
        filho2 = pai2[:ponto_corte] + pai1[ponto_corte:]

        filhos.append(filho1)
        filhos.append(filho2)

    return filhos

def mutacao(individuo):
    # inverte um gene: coloca ou retira um item da mochila
    posicao = random.randint(0, TAM_INDIVIDUO-1)
    individuo[posicao] = 1 - individuo[posicao]
    return individuo

def elitismo(populacao, fit):
    # reverse=True porque o maior fitness é o melhor
    ordenados = sorted(zip(fit, populacao), reverse=True)
    elite = []
    for i in range(N_ELITE):
        elite.append(ordenados[i][1])
    return elite

def algoritmo_genetico(taxa_mutacao):
    populacao = gerar_populacao(TAM_POPULACAO)
    fit = avaliar_populacao(populacao)

    #condição de parada = número máximo de gerações
    for _ in range(MAX_GERACOES):
        pais = selecao(populacao)
        filhos = cruzamento(pais)
        elite = elitismo(populacao, fit)

        # a mutação é só nos filhos, para não estragar a elite
        for i in range(len(filhos)):
            if random.random() < taxa_mutacao:
                filhos[i] = mutacao(filhos[i])

        populacao = filhos + elite
        fit = avaliar_populacao(populacao)

    melhor_fitness = max(fit)
    melhor_individuo = populacao[fit.index(melhor_fitness)]
    return melhor_individuo, melhor_fitness

def calcular_valor_otimo():
    # NÃO faz parte do algoritmo genético. Calcula a resposta exata
    # (programação dinâmica) só para contar quantas execuções a encontraram.
    melhor = [0] * (CAPACIDADE + 1)
    for peso, valor in ITENS:
        for c in range(CAPACIDADE, peso - 1, -1):
            melhor[c] = max(melhor[c], melhor[c - peso] + valor)
    return melhor[CAPACIDADE]

def executar_experimento(nome, taxa_mutacao, valor_otimo):
    resultados = []
    melhor_individuo = None
    melhor_fitness = -1

    for _ in range(N_EXECUCOES):
        individuo, f = algoritmo_genetico(taxa_mutacao)
        resultados.append(f)
        if f > melhor_fitness:
            melhor_fitness = f
            melhor_individuo = individuo

    itens_escolhidos = []
    for i in range(TAM_INDIVIDUO):
        if melhor_individuo[i] == 1:
            itens_escolhidos.append(i + 1)

    print("=====", nome, "=====")
    print("Taxa de mutação:", taxa_mutacao)
    print("Execuções:", len(resultados))
    print("Melhor resultado:", melhor_fitness)
    print("Média:", round(statistics.mean(resultados), 2))
    print("Desvio padrão:", round(statistics.stdev(resultados), 2))
    print("Pior resultado:", min(resultados))
    print("Execuções que acharam o ótimo:", resultados.count(valor_otimo), "de", N_EXECUCOES)
    print("Melhor indivíduo:", melhor_individuo)
    print("Itens escolhidos:", itens_escolhidos)
    print("Peso:", calcular_peso(melhor_individuo), "de", CAPACIDADE)
    print()

# MAIN

random.seed(SEMENTE)

valor_otimo = calcular_valor_otimo()
print("Valor ótimo do problema:", valor_otimo)
print()

executar_experimento("EXPERIMENTO 1 - configuração inicial", TAXA_MUTACAO_EXP1, valor_otimo)
executar_experimento("EXPERIMENTO 2 - configuração modificada", TAXA_MUTACAO_EXP2, valor_otimo)
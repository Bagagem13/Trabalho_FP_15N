# GRUPO: 15N

# Desenvolvam o trabalho neste ficheiro.
# Podem criar outros ficheiros e importá-los aqui.

# Se tivermos tempo podemos criar um sistema de login para o restaurante, para que cada cliente tenha uma carteira e possa pagar com o saldo que tem, e se n tiver saldo suficiente n pode adiciona o produto ao pedido

import sys

import os 

# ---------------------------------------------------------------
# DADOS
# ---------------------------------------------------------------
# ementa: código -> dicionário com os dados do artigo
EMENTA_EXEMPLO = {
    "E01": {"nome": "Sopa do dia", "categoria": "entrada", "preco": 2.50, "doses": 10},
    "E02": {"nome": "Pastéis de bacalhau", "categoria": "entrada", "preco": 3.80, "doses": 8},
    "P01": {"nome": "Bacalhau à Brás", "categoria": "prato", "preco": 9.90, "doses": 4},
    "P02": {"nome": "Frango assado", "categoria": "prato", "preco": 8.50, "doses": 6},
    "S01": {"nome": "Pudim", "categoria": "sobremesa", "preco": 2.80, "doses": 5},
    "B01": {"nome": "Água 0,5L", "categoria": "bebida", "preco": 1.20, "doses": 20},
}

# pedido: código -> quantidade pedida
PEDIDO_EXEMPLO = {"E01": 2, "P01": 1}

CATEGORIAS = ["entrada", "prato", "sobremesa", "bebida"]   # ordem na fatura
LIMITE_ENTREGA_GRATIS = 20.0
TAXA_ENTREGA = 2.50


# ---------------------------------------------------------------
# FICHEIROS
# ---------------------------------------------------------------
def ler_ementa(nome_ficheiro):
    """Abre o ficheiro, salta a 1.ª linha (cabeçalho) e devolve o
    dicionário da ementa. Linhas inválidas são avisadas e ignoradas.
    Se o ficheiro não existir, avisa e devolve None (ou {})."""
    ementa = {}

    try:
        with open(nome_ficheiro, "r", encoding="utf-8") as ficheiro:
            next(ficheiro, None)

            for linha in ficheiro:
                texto = linha.strip()
                if not texto:
                    print("Linha inválida ignorada:", texto)
                    continue

                campos = [campo.strip() for campo in texto.split(",")]
                if len(campos) != 5:
                    print("Linha inválida ignorada:", texto)
                    continue

                codigo, nome, categoria, preco_texto, doses_texto = campos

                try:
                    preco = float(preco_texto)
                    doses = int(doses_texto)
                except ValueError:
                    print("Linha inválida ignorada:", texto)
                    continue

                if (
                    not codigo
                    or not nome
                    or categoria not in CATEGORIAS
                    or codigo in ementa
                    or preco < 0
                    or doses < 0
                ):
                    print("Linha inválida ignorada:", texto)
                    continue

                ementa[codigo] = {
                    "nome": nome,
                    "categoria": categoria,
                    "preco": preco,
                    "doses": doses,
                }

    except FileNotFoundError:
        print("Erro: ficheiro não encontrado:", nome_ficheiro)
    except OSError as erro:
        print("Erro ao abrir o ficheiro:", erro)
    except UnicodeDecodeError:
        print("Erro: o ficheiro não está em formato UTF-8.")
        return {}
    return ementa


def guardar_ementa(ementa, nome_ficheiro):
    """Escreve o cabeçalho e uma linha por artigo, no MESMO formato
    do ficheiro original, com as doses atualizadas."""
    try:
        with open(nome_ficheiro,"w", encoding="utf-8") as ficheiro:
            ficheiro.write("codigo,nome,categoria,preco,doses\n")

            for codigo, artigo in ementa.items():
                ficheiro.write(
                    f"{codigo},{artigo['nome']},{artigo['categoria']},"
                    f"{artigo['preco']:.2f},{artigo['doses']}\n"
                )
    except OSError as erro:
        print("Erro ao guardar o ficheiro:", erro)
    pass


# ---------------------------------------------------------------
# VALIDAÇÃO DE INPUTS
# ---------------------------------------------------------------
def pedir_inteiro_positivo(mensagem):
    """Pede um número ao utilizador até ele escrever um inteiro > 0.
    Usa try/except ValueError. Devolve o inteiro."""
    while True:
        texto = input(mensagem).strip()
        try:
            valor = int(texto)
            if valor > 0:
                return valor
            print("Erro: introduza um número inteiro positivo.")
        except ValueError:
            print("Erro: introduza um número inteiro positivo.")


# ---------------------------------------------------------------
# CONSULTAR A EMENTA
# ---------------------------------------------------------------
def pedir_filtros():
    """Pergunta um filtro de cada vez (vazio = ignorar):
    categoria, preço máximo, só disponíveis, texto no nome.
    Devolve um dicionário, ex.: {"categoria": "prato", "preco_max": 9.0}"""
    filtros = {}
    escolha = input("Deseja aplicar filtros? (s/n): ").strip().lower()
    while escolha != "s" and escolha != "n":
        escolha = input("Deseja aplicar filtros? (s/n): ").strip().lower()
    if escolha == "s":
        print("\nFiltros (carregue em Enter para ignorar)")
        print("-" * 40)
        while True:
            categoria = input(f"Categoria: ({', '.join(CATEGORIAS)}): ").strip().lower()
            if categoria == "":
                break
            if categoria in CATEGORIAS:
                filtros["categoria"] = categoria
                break
            print("Erro: categoria inválida.")

        while True:
            num = input("Preço máximo: ").strip().replace(",", ".")
            if num == "":
                break
            try:
                preco_max = float(num)
                if preco_max >= 0:
                    filtros["preco_max"] = preco_max
                    break
                print("Erro: introduza um preço igual ou superior a 0.")
            except ValueError:
                print("Erro: introduza um número.")

        while True:
            resposta = input("Só artigos disponíveis? (s/n): ").strip().lower()
            if resposta in ("", "n"):
                break
            if resposta == "s":
                filtros["disponiveis"] = True
                break
            print("Erro: responda 's' ou 'n'.")

        texto_nome = input("Texto no nome: ").strip()
        if texto_nome:
            filtros["texto"] = texto_nome
        print()
        return filtros
    else:
        pass


def passa_filtros(artigo, filtros):
    """Devolve True se o artigo cumprir todos os filtros ativos."""
    if not filtros:
        return True

    categoria = filtros.get("categoria")
    if categoria and artigo["categoria"].lower() != str(categoria).lower():
        return False

    preco_max = filtros.get("preco_max")
    if preco_max is not None and artigo["preco"] > preco_max:
        return False

    apenas_disponiveis = filtros.get("disponiveis", filtros.get("so_disponiveis", False))
    if apenas_disponiveis and artigo["doses"] <= 0:
        return False

    texto = filtros.get("texto")
    if texto and str(texto).lower() not in artigo["nome"].lower():
        return False

    return True


def mostrar_ementa(ementa, pedido, filtros=None):
    """Imprime a ementa em tabela (código, nome, categoria, preço, doses),
    só com os artigos que passam nos filtros."""
    artigos = []
    for codigo, artigo in ementa.items():
        artigo_visto = artigo.copy()
        artigo_visto["doses"] -= pedido.get(codigo, 0)

        if passa_filtros(artigo_visto, filtros):
            artigos.append((codigo, artigo_visto))

    print(f"{'Código':<8} {'Nome':<35} {'Categoria':<12} {'Preço':>8} {'Doses':>8}")
    print("-" * 75)

    if not artigos:
        print("Nenhum artigo corresponde aos filtros.")
        return

    for codigo, artigo in artigos:
        print(
            f"{codigo:<8} "
            f"{artigo['nome']:<35} "
            f"{artigo['categoria']:<12} "
            f"{artigo['preco']:>7.2f} € "
            f"{artigo['doses']:>5}"
        )
    

# ---------------------------------------------------------------
# PEDIDO
# ---------------------------------------------------------------
def adicionar_ao_pedido(ementa, pedido):
    """Pede código e quantidade. Valida: código existe, quantidade válida,
    (já pedido + nova quantidade) <= doses. Se o artigo já estiver no
    pedido, soma à quantidade existente."""
    
    codigo = input("Código do artigo: ").strip().upper()

    if codigo not in ementa:
        print("Erro: código inexistente.")
        return

    artigo = ementa[codigo]
    quantidade_no_pedido = pedido.get(codigo, 0)
    doses_disponiveis = artigo["doses"] - quantidade_no_pedido

    if doses_disponiveis <= 0:
        print("Erro: artigo sem doses disponíveis.")
        return

    quantidade = pedir_inteiro_positivo("Quantidade: ")

    if quantidade > doses_disponiveis:
        print("Erro: quantidade superior às doses disponíveis.")
        return

    pedido[codigo] = quantidade_no_pedido + quantidade
    print(
        f"Adicionado ao pedido: {artigo['nome']} "
        f"(quantidade: {pedido[codigo]})."
    )

def calcular_desconto(subtotal):
    """Aplica a regra de desconto promocional (a definir e documentar
    no README). Devolve o valor do desconto em euros."""

    if subtotal >= 45:
        return subtotal * 0.15
    elif subtotal >= 30:
        return subtotal * 0.10
    else:
        return 0

def calcular_totais(ementa, pedido):
    """Devolve (subtotal, desconto, taxa_entrega, total).
    Taxa de 2,50 € se o valor (já com desconto) for < 20 €.
    Pedido vazio -> sem taxa. É usada pelo pedido E pela fatura."""
    subtotal = 0
    for codigo in pedido:
        subtotal += ementa[codigo]["preco"] * pedido[codigo]
    subtotal = round(subtotal, 2)

    desconto = round(calcular_desconto(subtotal), 2)
    valor_com_desconto = round(subtotal - desconto, 2)

    if 0 < valor_com_desconto < LIMITE_ENTREGA_GRATIS:
        taxa_entrega = TAXA_ENTREGA
    else:
        taxa_entrega = 0

    total = round(valor_com_desconto + taxa_entrega, 2)
    return subtotal, desconto, taxa_entrega, total


def mostrar_pedido(ementa, pedido):
    """Lista nomes, quantidades, subtotal, desconto, taxa e total.
    Se o pedido estiver vazio, avisa."""
    
    subtotal, desconto, taxa_entrega, total = calcular_totais(ementa, pedido)
    if not pedido:
        print("O pedido está vazio!")
        return
    
    print(f"{'PEDIDO':^32}")
    print("-" * 32)    
    for codigo in pedido:
        artigo = ementa[codigo]
        print("{}x {}".format(pedido[codigo], artigo['nome']))
    print("\nTaxa de entrega: {:.2f}€\nTotal: {:.2f}€".format(taxa_entrega, total))
    return


def pagar_e_faturar(ementa, pedido):
    """Se o pedido estiver vazio, avisa e sai.
    Senão: apresenta a fatura e pede confirmação antes de abater as
    doses vendidas na ementa e esvaziar o pedido."""
    if not pedido:
        print("O seu pedido está vazio.")
        return

    imprimir_fatura(ementa, pedido)

    while True:
        confirmacao = input(
            "Confirmar pagamento? (1 - Confirmar, 2 - Voltar): "
        ).strip()
        if confirmacao in ("1", "2"):
            break
        print("Erro: introduza 1 para confirmar ou 2 para voltar.")

    if confirmacao == "2":
        print("Pagamento cancelado. O pedido foi mantido.")
        return

    for codigo, quantidade in pedido.items():
        ementa[codigo]["doses"] -= quantidade

    pedido.clear()
    print("Pagamento efetuado. Obrigado!")

def imprimir_fatura(ementa, pedido):
    """Tabela formatada, organizada por categoria (ordem de CATEGORIAS),
    com nome, quantidade, preço unitário, valor da linha, e no fim
    subtotal, desconto, taxa de entrega e total."""
    print("\n" + "=" * 64)
    print(f"{'FATURA':^64}")
    print("=" * 64)
    print(f"{'Artigo':<35} {'Qtd':>4} {'Preço':>10} {'Valor':>10}")

    for categoria in CATEGORIAS:
        # artigos do pedido que pertencem a esta categoria
        codigos = []
        for codigo in pedido:
            if ementa[codigo]["categoria"] == categoria:
                codigos.append(codigo)

        if codigos:
            print("-" * 64)
            print(categoria.upper())

            for codigo in codigos:
                artigo = ementa[codigo]
                quantidade = pedido[codigo]
                valor = artigo["preco"] * quantidade
                print(
                    f"{artigo['nome']:<35} {quantidade:>3} "
                    f"{artigo['preco']:>11.2f} € {valor:>8.2f} €"
                )

    subtotal, desconto, taxa_entrega, total = calcular_totais(ementa, pedido)

    print("=" * 64)
    print(f"{'Subtotal':<51}{subtotal:>11.2f} €")
    print(f"{'Desconto':<51}{desconto:>11.2f} €")
    print(f"{'Taxa de entrega':<51}{taxa_entrega:>11.2f} €")
    print(f"{'TOTAL':<51}{total:>11.2f} €")
    print("=" * 64)
# ---------------------------------------------------------------
# PROGRAMA PRINCIPAL
# ---------------------------------------------------------------
def mostrar_menu():
    """Imprime as opções do menu."""
    print("\n=== RESTAURANTE TAKE-AWAY ===")
    print("1 - Ver ementa")
    print("2 - Adicionar artigo ao pedido")
    print("3 - Ver pedido")
    print("4 - Pagar e emitir fatura")
    print("0 - Terminar e guardar")


def main():
    """Lê o ficheiro (argumento da linha de comando ou 'ementa.txt'),
    corre o ciclo do menu e, ao sair, guarda as doses atualizadas."""
    ficheiro = sys.argv[1] if len(sys.argv) > 1 else "ementa.txt"
    ementa = ler_ementa(ficheiro)
    if not ementa:
        print("Não foi possível carregar a ementa.")
        return

    pedido = {}

    while True:

        mostrar_menu()
        opcao = input("Opção: ").strip()
        if opcao == "1":
            mostrar_ementa(ementa, pedido, pedir_filtros())
        elif opcao == "2":
            adicionar_ao_pedido(ementa, pedido)
        elif opcao == "3":
            mostrar_pedido(ementa, pedido)
        elif opcao == "4":
            pagar_e_faturar(ementa, pedido)
        elif opcao == "0":
            guardar_ementa(ementa, ficheiro)
            print("Até à próxima!")
            break
        else:
            print("Opção inválida.")
        

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma interrompido. As alterações não foram guardadas.")
# GRUPO: 15N

# Desenvolvam o trabalho neste ficheiro.
# Podem criar outros ficheiros e importá-los aqui.

import math
import os
import sys
from getpass import getpass

# ---------------------------------------------------------------
# DADOS
# ---------------------------------------------------------------
# ementa: código -> dicionário com os dados do artigo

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
        return True
    except OSError as erro:
        print("Erro ao guardar o ficheiro:", erro)
        return False


def ler_contas(nome_ficheiro):
    """Lê utilizador, palavra-passe, saldo e tipo do ficheiro de contas."""
    contas = {}
    try:
        with open(nome_ficheiro, "r", encoding="utf-8") as ficheiro:
            next(ficheiro, None)
            for linha in ficheiro:
                campos = [campo.strip() for campo in linha.strip().split(",")]
                if len(campos) not in (3, 4):
                    print("Conta inválida ignorada:", linha.strip())
                    continue

                if len(campos) == 3:
                    utilizador, password, saldo_texto = campos
                    tipo = "cliente"
                else:
                    utilizador, password, saldo_texto, tipo = campos

                try:
                    saldo = float(saldo_texto)
                except ValueError:
                    print("Conta inválida ignorada:", linha.strip())
                    continue

                if (
                    not utilizador
                    or not password
                    or tipo not in ("cliente", "admin")
                    or not math.isfinite(saldo)
                    or saldo < 0
                    or utilizador.casefold() in contas
                ):
                    print("Conta inválida ignorada:", linha.strip())
                    continue

                contas[utilizador.casefold()] = {
                    "utilizador": utilizador,
                    "password": password,
                    "saldo": round(saldo, 2),
                    "tipo": tipo,
                }

    except FileNotFoundError:
        return contas
    except OSError as erro:
        print("Erro ao abrir o ficheiro de contas:", erro)
        return None
    except UnicodeDecodeError:
        print("Erro: o ficheiro de contas não está em formato UTF-8.")
        return None
    return contas


def guardar_contas(contas, nome_ficheiro):
    """Guarda contas no formato texto utilizador,password,saldo,tipo."""
    try:
        with open(nome_ficheiro, "w", encoding="utf-8") as ficheiro:
            ficheiro.write("utilizador,password,saldo,tipo\n")
            for conta in contas.values():
                ficheiro.write(
                    f"{conta['utilizador']},{conta['password']},"
                    f"{conta['saldo']:.2f},{conta['tipo']}\n"
                )
    except OSError as erro:
        print("Erro ao guardar o ficheiro de contas:", erro)
        return False
    return True


def pedir_palavra_passe(opcional=False, mensagem="Nova palavra-passe"):
    """Pede e confirma uma palavra-passe, sem a mostrar no ecrã."""
    while True:
        password = getpass(f"{mensagem} (mínimo 8 caracteres): ").strip()
        if not password and opcional:
            return ""
        if len(password) < 8:
            print("Erro: a palavra-passe deve ter pelo menos 8 caracteres.")
            continue
        if "," in password:
            print("Erro: a palavra-passe não pode conter vírgulas.")
            continue

        confirmar = getpass("Confirme a palavra-passe: ").strip()
        if password == confirmar:
            return password
        print("Erro: as palavras-passe não coincidem.")


def iniciar_sessao(contas, ficheiro_contas):
    """Permite iniciar sessão, criar contas ou configurar o admin."""
    while True:
        print("\n=== CONTA DE CLIENTE ===")
        print("1 - Iniciar sessão")
        print("2 - Criar conta")
        print("3 - Criar conta de administrador")
        print("0 - Sair")
        opcao = input("Opção: ").strip()

        if opcao == "0":
            return None

        if opcao == "1":
            utilizador = input("Utilizador: ").strip()
            conta = contas.get(utilizador.casefold())
            password = getpass("Palavra-passe: ").strip()
            if conta and conta["password"] == password:
                tipo = "administrador" if conta["tipo"] == "admin" else "cliente"
                print(f"Bem-vindo/a, {tipo} {conta['utilizador']}!")
                return conta
            print("Erro: utilizador ou palavra-passe incorretos.")
            continue

        if opcao == "3":
            utilizador = input("Utilizador do administrador: ").strip()
            if not utilizador or "," in utilizador:
                print("Erro: o utilizador é obrigatório e não pode conter vírgulas.")
                continue
            chave = utilizador.casefold()
            if chave in contas:
                print("Erro: esse utilizador já existe.")
                continue

            password = pedir_palavra_passe(
                mensagem="Palavra-passe do administrador"
            )
            conta = {
                "utilizador": utilizador,
                "password": password,
                "saldo": 0.0,
                "tipo": "admin",
            }
            contas[chave] = conta
            if not guardar_contas(contas, ficheiro_contas):
                del contas[chave]
                continue
            print(f"Conta de administrador criada. Bem-vindo/a, {utilizador}!")
            return conta

        if opcao == "2":
            utilizador = input("Novo utilizador: ").strip()
            if not utilizador or "," in utilizador:
                print("Erro: o utilizador é obrigatório e não pode conter vírgulas.")
                continue

            chave = utilizador.casefold()
            if chave in contas:
                print("Erro: esse utilizador já existe.")
                continue

            password = pedir_palavra_passe()
            saldo = pedir_saldo_inicial()
            conta = {
                "utilizador": utilizador,
                "password": password,
                "saldo": saldo,
                "tipo": "cliente",
            }
            contas[chave] = conta
            if not guardar_contas(contas, ficheiro_contas):
                del contas[chave]
                continue
            print(f"Conta criada. Bem-vindo/a, {utilizador}!")
            return conta

        print("Opção inválida.")


def pedir_saldo_inicial():
    """Pede saldo inicial; Enter representa zero."""
    while True:
        texto = input("Saldo inicial (Enter para 0): ").strip().replace(",", ".")
        if not texto:
            return 0.0
        try:
            saldo = float(texto)
            if math.isfinite(saldo) and saldo >= 0:
                return round(saldo, 2)
        except ValueError:
            pass
        print("Erro: introduza um saldo válido igual ou superior a 0.")


def adicionar_saldo(conta, contas, ficheiro_contas):
    """Carrega saldo na carteira e guarda a alteração."""
    while True:
        texto = input("Valor a adicionar (€): ").strip().replace(",", ".")
        try:
            valor = round(float(texto), 2)
            if math.isfinite(valor) and valor > 0:
                break
        except ValueError:
            pass
        print("Erro: introduza um valor superior a 0.")

    saldo_anterior = conta["saldo"]
    conta["saldo"] = round(saldo_anterior + valor, 2)
    if not guardar_contas(contas, ficheiro_contas):
        conta["saldo"] = saldo_anterior
        return
    print(f"Saldo atualizado: {conta['saldo']:.2f} €")


def pedir_numero(mensagem, tipo, minimo):
    """Pede um número inteiro ou decimal que respeite o mínimo indicado."""
    while True:
        texto = input(mensagem).strip()
        if tipo is float:
            texto = texto.replace(",", ".")
        try:
            valor = tipo(texto)
            if tipo is float and not math.isfinite(valor):
                raise ValueError
            if valor >= minimo:
                return round(valor, 2) if tipo is float else valor
        except ValueError:
            pass
        if tipo is int:
            requisito = "positivo" if minimo > 0 else "igual ou superior a 0"
            print(f"Erro: introduza um número inteiro {requisito}.")
        else:
            print("Erro: introduza um número igual ou superior a 0.")


def admin_adicionar_artigo(ementa, ficheiro_ementa):
    codigo = input("Código do artigo: ").strip().upper()
    nome = input("Nome do artigo: ").strip()
    if (
        not codigo
        or "," in codigo
        or codigo in ementa
        or not nome
        or "," in nome
    ):
        print("Erro: código repetido/inválido ou nome vazio/com vírgula.")
        return

    categoria = input(
        f"Categoria ({', '.join(CATEGORIAS)}): "
    ).strip().lower()
    if categoria not in CATEGORIAS:
        print("Erro: categoria inválida.")
        return

    artigo = {
        "nome": nome,
        "categoria": categoria,
        "preco": pedir_numero("Preço (€): ", float, 0),
        "doses": pedir_numero("Doses disponíveis: ", int, 0),
    }
    ementa[codigo] = artigo
    if not guardar_ementa(ementa, ficheiro_ementa):
        del ementa[codigo]
        return
    print("Artigo adicionado.")


def admin_editar_artigo(ementa, ficheiro_ementa):
    codigo = input("Código do artigo a editar: ").strip().upper()
    if codigo not in ementa:
        print("Erro: código inexistente.")
        return

    anterior = ementa[codigo]
    artigo = anterior.copy()
    nome = input(f"Nome [{artigo['nome']}] (Enter mantém): ").strip()
    if nome:
        if "," in nome:
            print("Erro: o nome não pode conter vírgulas.")
            return
        artigo["nome"] = nome

    categoria = input(
        f"Categoria [{artigo['categoria']}] "
        f"({', '.join(CATEGORIAS)}; Enter mantém): "
    ).strip().lower()
    if categoria:
        if categoria not in CATEGORIAS:
            print("Erro: categoria inválida.")
            return
        artigo["categoria"] = categoria

    preco = input(
        f"Preço [{artigo['preco']:.2f} €] (Enter mantém): "
    ).strip()
    if preco:
        try:
            artigo["preco"] = float(preco.replace(",", "."))
        except ValueError:
            print("Erro: preço inválido.")
            return
        if not math.isfinite(artigo["preco"]) or artigo["preco"] < 0:
            print("Erro: o preço deve ser igual ou superior a 0.")
            return
        artigo["preco"] = round(artigo["preco"], 2)

    doses = input(
        f"Doses [{artigo['doses']}] (Enter mantém): "
    ).strip()
    if doses:
        try:
            artigo["doses"] = int(doses)
        except ValueError:
            print("Erro: número de doses inválido.")
            return
        if artigo["doses"] < 0:
            print("Erro: as doses não podem ser negativas.")
            return

    ementa[codigo] = artigo
    if not guardar_ementa(ementa, ficheiro_ementa):
        ementa[codigo] = anterior
        return
    print("Artigo atualizado.")


def admin_remover_artigo(ementa, ficheiro_ementa):
    codigo = input("Código do artigo a remover: ").strip().upper()
    if codigo not in ementa:
        print("Erro: código inexistente.")
        return
    confirmacao = input(
        f"Confirma remover {ementa[codigo]['nome']}? (s/n): "
    ).strip().lower()
    if confirmacao != "s":
        return

    artigo = ementa.pop(codigo)
    if not guardar_ementa(ementa, ficheiro_ementa):
        ementa[codigo] = artigo
        return
    print("Artigo removido.")


def admin_listar_utilizadores(contas):
    print(f"\n{'Utilizador':<25} {'Tipo':<15} {'Saldo':>12}")
    print("-" * 54)
    for conta in contas.values():
        tipo = "Admin" if conta["tipo"] == "admin" else "Cliente"
        print(f"{conta['utilizador']:<25} {tipo:<15} {conta['saldo']:>9.2f} €")


def admin_adicionar_utilizador(contas, ficheiro_contas):
    utilizador = input("Novo utilizador: ").strip()
    if not utilizador or "," in utilizador:
        print("Erro: o utilizador é obrigatório e não pode conter vírgulas.")
        return

    chave = utilizador.casefold()
    if chave in contas:
        print("Erro: esse utilizador já existe.")
        return

    password = pedir_palavra_passe()
    conta = {
        "utilizador": utilizador,
        "password": password,
        "saldo": pedir_saldo_inicial(),
        "tipo": "cliente",
    }
    contas[chave] = conta
    if not guardar_contas(contas, ficheiro_contas):
        del contas[chave]
        return
    print("Utilizador criado.")


def admin_editar_utilizador(contas, ficheiro_contas):
    utilizador = input("Utilizador a editar: ").strip()
    chave = utilizador.casefold()
    conta = contas.get(chave)
    if conta is None:
        print("Erro: utilizador não encontrado.")
        return

    while True:
        print(f"\n=== EDITAR UTILIZADOR: {conta['utilizador']} ===")
        if conta["tipo"] == "cliente":
            print("1 - Editar saldo")
            print("2 - Promover a administrador")
            print("3 - Mudar palavra-passe")
        else:
            print("1 - Editar saldo")
            print("2 - Rebaixar a cliente")
        print("0 - Voltar")
        opcao = input("Opção: ").strip()

        if opcao == "0":
            return

        if opcao == "1":
            saldo_anterior = conta["saldo"]
            conta["saldo"] = pedir_numero("Novo saldo (€): ", float, 0)
            if not guardar_contas(contas, ficheiro_contas):
                conta["saldo"] = saldo_anterior
                continue
            print("Saldo atualizado.")
        elif conta["tipo"] == "cliente" and opcao == "2":
            admin_alterar_tipo(conta, "admin", contas, ficheiro_contas)
        elif conta["tipo"] == "cliente" and opcao == "3":
            password_anterior = conta["password"]
            nova_password = pedir_palavra_passe(
                opcional=True,
                mensagem="Nova palavra-passe (Enter mantém a atual)",
            )
            if not nova_password:
                continue
            conta["password"] = nova_password
            if not guardar_contas(contas, ficheiro_contas):
                conta["password"] = password_anterior
                continue
            print("Palavra-passe atualizada.")
        elif conta["tipo"] == "admin" and opcao == "2":
            admin_alterar_tipo(conta, "cliente", contas, ficheiro_contas)
        else:
            print("Opção inválida.")


def admin_alterar_tipo(conta, novo_tipo, contas, ficheiro_contas):
    if novo_tipo == "admin":
        pergunta = f"Promover {conta['utilizador']} a administrador? (s/n): "
        sucesso = f"{conta['utilizador']} promovido/a a administrador."
    else:
        pergunta = f"Rebaixar {conta['utilizador']} a cliente? (s/n): "
        sucesso = f"{conta['utilizador']} rebaixado/a a cliente."

    if input(pergunta).strip().lower() != "s":
        return

    tipo_anterior = conta["tipo"]
    conta["tipo"] = novo_tipo
    if not guardar_contas(contas, ficheiro_contas):
        conta["tipo"] = tipo_anterior
        return
    print(sucesso)


def admin_remover_utilizador(contas, ficheiro_contas):
    utilizador = input("Utilizador a remover: ").strip()
    chave = utilizador.casefold()
    conta = contas.get(chave)
    if conta is None or conta["tipo"] == "admin":
        print("Erro: cliente não encontrado.")
        return

    confirmacao = input(
        f"Confirma remover a conta de {conta['utilizador']}? (s/n): "
    ).strip().lower()
    if confirmacao != "s":
        return

    del contas[chave]
    if not guardar_contas(contas, ficheiro_contas):
        contas[chave] = conta
        return
    print("Conta removida.")


def menu_admin(ementa, ficheiro_ementa, contas, ficheiro_contas):
    while True:
        print("\n=== MENU DO ADMINISTRADOR ===")
        print("1 - Ver ementa")
        print("2 - Ver artigos")
        print("3 - Ver utilizadores")
        print("0 - Terminar sessão")
        opcao = input("Opção: ").strip()

        if opcao == "1":
            mostrar_ementa(ementa, {})
        elif opcao == "2":
            print("\n=== MENU DOS ARTIGOS ===")
            print("1 - Adicionar artigo")
            print("2 - Editar artigo/preço/stock")
            print("3 - Remover artigo")
            print("0 - Voltar")
            opcao = input("Opção: ").strip()

            if opcao == "1":
                admin_adicionar_artigo(ementa, ficheiro_ementa)
            elif opcao == "2":
                admin_editar_artigo(ementa, ficheiro_ementa)
            elif opcao == "3":
                admin_remover_artigo(ementa, ficheiro_ementa)
            elif opcao == "0":
                continue
            else:
                print("Opção inválida.")
        elif opcao == "3":
            print("\n=== MENU DOS UTILIZADORES ===")
            print("1 - Listar utilizadores")
            print("2 - Adicionar utilizador")
            print("3 - Editar utilizador")
            print("4 - Remover utilizador")
            print("0 - Voltar")
            opcao = input("Opção: ").strip()

            if opcao == "1":
                admin_listar_utilizadores(contas)
            elif opcao == "2":
                admin_adicionar_utilizador(contas, ficheiro_contas)
            elif opcao == "3":
                admin_editar_utilizador(contas, ficheiro_contas)
            elif opcao == "4":
                admin_remover_utilizador(contas, ficheiro_contas)
            elif opcao == "0":
                continue
            else:
                print("Opção inválida.")
        elif opcao == "0":
            print("Sessão de administrador terminada.")
            return
        else:
            print("Opção inválida.")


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
def adicionar_ao_pedido(ementa, pedido, conta):
    """Pede código e quantidade. Valida: código existe, quantidade válida,
    (já pedido + nova quantidade) <= doses. Se o artigo já estiver no
    pedido, soma à quantidade existente, desde que o total caiba no saldo."""
    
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

    quantidade = pedir_numero("Quantidade: ", int, 1)

    if quantidade > doses_disponiveis:
        print("Erro: quantidade superior às doses disponíveis.")
        return

    pedido_proposto = pedido.copy()
    pedido_proposto[codigo] = quantidade_no_pedido + quantidade
    total_proposto = calcular_totais(ementa, pedido_proposto)[3]
    if total_proposto > conta["saldo"]:
        print(
            f"Saldo insuficiente: o pedido ficaria em {total_proposto:.2f} €, "
            f"mas a carteira tem {conta['saldo']:.2f} €."
        )
        return

    pedido[codigo] = pedido_proposto[codigo]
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


def pagar_e_faturar(ementa, pedido, conta, contas, ficheiro_contas):
    """Se o pedido estiver vazio, avisa e sai.
    Senão: apresenta a fatura e pede confirmação antes de abater as
    doses, cobrar a carteira e esvaziar o pedido."""
    if not pedido:
        print("O seu pedido está vazio.")
        return

    total = calcular_totais(ementa, pedido)[3]
    if total > conta["saldo"]:
        print(
            f"Saldo insuficiente: precisa de {total:.2f} €, "
            f"mas a carteira tem {conta['saldo']:.2f} €."
        )
        return

    imprimir_fatura(ementa, pedido)
    print(f"Saldo disponível: {conta['saldo']:.2f} €")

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

    saldo_anterior = conta["saldo"]
    conta["saldo"] = round(saldo_anterior - total, 2)
    if not guardar_contas(contas, ficheiro_contas):
        conta["saldo"] = saldo_anterior
        print("Pagamento não efetuado; o pedido foi mantido.")
        return

    for codigo, quantidade in pedido.items():
        ementa[codigo]["doses"] -= quantidade

    pedido.clear()
    print(f"Pagamento efetuado. Saldo restante: {conta['saldo']:.2f} €. Obrigado!")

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
def mostrar_menu(conta):
    """Imprime as opções do menu."""
    print(f"\n=== RESTAURANTE TAKE-AWAY | {conta['utilizador']} | "
          f"Saldo: {conta['saldo']:.2f} € ===")
    print("1 - Ver ementa")
    print("2 - Adicionar artigo ao pedido")
    print("3 - Ver pedido")
    print("4 - Pagar e emitir fatura")
    print("5 - Adicionar saldo à carteira")
    print("0 - Terminar e guardar")


def main():
    """Lê o ficheiro (argumento da linha de comando ou 'ementa.txt'),
    corre o ciclo do menu e, ao sair, guarda as doses atualizadas."""
    ficheiro = sys.argv[1] if len(sys.argv) > 1 else "ementa.txt"
    ementa = ler_ementa(ficheiro)
    if not ementa:
        print("Não foi possível carregar a ementa.")
        return

    ficheiro_contas = "contas.txt"
    contas = ler_contas(ficheiro_contas)
    if contas is None:
        return

    conta = iniciar_sessao(contas, ficheiro_contas)
    if conta is None:
        return

    if conta["tipo"] == "admin":
        menu_admin(ementa, ficheiro, contas, ficheiro_contas)
        guardar_ementa(ementa, ficheiro)
        return

    pedido = {}

    while True:

        mostrar_menu(conta)
        opcao = input("Opção: ").strip()
        if opcao == "1":
            mostrar_ementa(ementa, pedido, pedir_filtros())
        elif opcao == "2":
            adicionar_ao_pedido(ementa, pedido, conta)
        elif opcao == "3":
            mostrar_pedido(ementa, pedido)
        elif opcao == "4":
            pagar_e_faturar(
                ementa, pedido, conta, contas, ficheiro_contas
            )
        elif opcao == "5":
            adicionar_saldo(conta, contas, ficheiro_contas)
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
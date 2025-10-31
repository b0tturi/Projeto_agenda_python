import csv
import os

ARQUIVO_DB = "database.csv"
CAMPOS = ["nome", "telefone", "email", "endereco"]

# Banco em memória
Agenda = {
    "Erick": {
        "telefone": "123132-1202",
        "email": "ericklouco@coidalouco.com",
        "endereco": "Av. Tadeu Judas",
    },
    "Beatriz": {
        "telefone": "9292929-1202",
        "email": "beatrizlouco@coidalouco.com",
        "endereco": "Av. São Judas",
    },
}

def normalizar_nome(nome: str) -> str:
    """Mantém a primeira letra maiúscula de cada palavra para padronizar a exibição."""
    return " ".join(p.capitalize() for p in nome.strip().split())

def _encontra_chave_casefold(nome_busca: str):
    """Retorna a chave real do contato tratando maiúsc./minúsc. Se não achar, None."""
    alvo = nome_busca.casefold().strip()
    for k in Agenda.keys():
        if k.casefold().strip() == alvo:
            return k
    return None

def mostrar_contatos():
    if not Agenda:
        print("Agenda vazia.")
        return
    print("\n==== CONTATOS ====")
    for contato in sorted(Agenda.keys(), key=lambda x: x.casefold()):
        buscar_contato(contato)

def buscar_contato(contato):
    chave = _encontra_chave_casefold(contato)
    if chave is None:
        print("Contato inexistente.")
        return
    dados = Agenda[chave]
    print(f"Nome: {chave}")
    print(f"Telefone: {dados.get('telefone','')}")
    print(f"Email: {dados.get('email','')}")
    print(f"Endereço: {dados.get('endereco','')}")
    print("-" * 36)

def ler_detalhes_contato():
    telefone = input("Digite o número do telefone: ").strip()
    email = input("Digite o email: ").strip()
    endereco = input("Digite o endereço: ").strip()
    return telefone, email, endereco

def incluir_editar_contato(contato, telefone, email, endereco):
    nome_fmt = normalizar_nome(contato)
    Agenda[nome_fmt] = {"telefone": telefone, "email": email, "endereco": endereco}
    salvar()
    print(f">>>>> Contato '{nome_fmt}' adicionado/editado com sucesso!")
    buscar_contato(nome_fmt)

def excluir_contato(contato):
    chave = _encontra_chave_casefold(contato)
    if chave is None:
        print("Contato inexistente.")
        return
    Agenda.pop(chave)
    salvar()
    print(f">>>>> Contato '{chave}' deletado com sucesso!")
    print("-" * 32)

def exportar_contatos(nome_do_arquivo):
    try:
        with open(nome_do_arquivo, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CAMPOS)
            writer.writeheader()
            for contato, dados in Agenda.items():
                writer.writerow(
                    {
                        "nome": contato,
                        "telefone": dados.get("telefone", ""),
                        "email": dados.get("email", ""),
                        "endereco": dados.get("endereco", ""),
                    }
                )
        print(">>>>>>>> Agenda exportada com sucesso.")
    except Exception as error:
        print(">>>>>>> Algum erro ocorreu ao exportar contatos.")
        print(error)

def importar_contatos(nome_do_arquivo):
    try:
        with open(nome_do_arquivo, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            faltando = [c for c in CAMPOS if c not in (reader.fieldnames or [])]
            if faltando:
                print(f">>>> Arquivo inválido. Faltando colunas: {faltando}")
                return

            for i, row in enumerate(reader, start=2):  # inicia em 2 por causa do header
                nome = row.get("nome", "").strip()
                telefone = row.get("telefone", "").strip()
                email = row.get("email", "").strip()
                endereco = row.get("endereco", "").strip()

                if not nome:
                    print(f">>> Linha {i} ignorada (nome vazio).")
                    continue

                incluir_editar_contato(nome, telefone, email, endereco)
        print(">>>>>>>> Importação concluída.")
    except FileNotFoundError:
        print(">>>> Arquivo não encontrado.")
    except Exception as error:
        print(">>>> Algum erro inesperado ocorreu ao importar.")
        print(error)

def salvar():
    # Salva sempre no arquivo padrão
    exportar_contatos(ARQUIVO_DB)

def carregar():
    if not os.path.exists(ARQUIVO_DB):
        # Primeira execução: cria arquivo com os contatos iniciais
        salvar()
        print(">>> Database criado e carregado com contatos iniciais.")
        return

    try:
        with open(ARQUIVO_DB, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                print(">>> Database vazio. Nenhum contato carregado.")
                return
            if any(c not in reader.fieldnames for c in CAMPOS):
                print(">>> Database com formato inválido. Recriando a partir do que há em memória.")
                salvar()
                return

            Agenda.clear()
            for row in reader:
                nome = normalizar_nome(row.get("nome", ""))
                if not nome:
                    continue
                Agenda[nome] = {
                    "telefone": row.get("telefone", "").strip(),
                    "email": row.get("email", "").strip(),
                    "endereco": row.get("endereco", "").strip(),
                }
        print(">>> Database carregado com sucesso.")
        print(f">>>>>> {len(Agenda)} contatos carregados.")
    except Exception as error:
        print(">>>> Erro ao carregar database.")
        print(error)

def imprimir_menu():
    print("\n------------------------------------")
    print("1 - Mostrar todos os contatos")
    print("2 - Buscar contato")
    print("3 - Incluir contato")
    print("4 - Editar contato")
    print("5 - Excluir contato")
    print("6 - Exportar contatos (CSV)")
    print("7 - Importar contatos (CSV)")
    print("0 - Fechar agenda")

# Início do programa
if __name__ == "__main__":
    carregar()
    while True:
        imprimir_menu()
        opcao = input("Escolha uma opção: ").strip()
        if opcao == "1":
            mostrar_contatos()
        elif opcao == "2":
            contato = input("Digite o nome do contato: ").strip()
            buscar_contato(contato)
        elif opcao == "3":
            contato = input("Digite o nome do contato: ").strip()
            if _encontra_chave_casefold(contato) is not None:
                print(f">>>>>> Contato já existente: {normalizar_nome(contato)}")
            else:
                telefone, email, endereco = ler_detalhes_contato()
                incluir_editar_contato(contato, telefone, email, endereco)
        elif opcao == "4":
            contato = input("Digite o nome do contato: ").strip()
            if _encontra_chave_casefold(contato) is None:
                print(">>> Contato inexistente.")
            else:
                print(f">>>>>> Editando contato: {normalizar_nome(contato)}")
                telefone, email, endereco = ler_detalhes_contato()
                incluir_editar_contato(contato, telefone, email, endereco)
        elif opcao == "5":
            contato = input("Digite o nome do contato: ").strip()
            excluir_contato(contato)
        elif opcao == "6":
            nome_do_arquivo = input("Digite o nome do arquivo para exportar (ex: contatos.csv): ").strip()
            if not nome_do_arquivo:
                nome_do_arquivo = ARQUIVO_DB
            exportar_contatos(nome_do_arquivo)
        elif opcao == "7":
            nome_do_arquivo = input("Digite o nome do arquivo para importar (ex: contatos.csv): ").strip()
            importar_contatos(nome_do_arquivo)
        elif opcao == "0":
            print(">>>> Fechando programa. Até mais!")
            break
        else:
            print(">>>> Opção inválida.")


   









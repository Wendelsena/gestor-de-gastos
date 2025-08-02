from app.database import Base, engine, SessionLocal
from app.models import Entrada, Saida

Base.metadata.create_all(bind=engine)

def adicionar_entrada():
    descricao = input("Descrição da entrada: ")
    valor = float(input("Valor (R$): "))
    with SessionLocal() as session:
        nova_entrada = Entrada(descricao=descricao, valor=valor)
        session.add(nova_entrada)
        session.commit()
        print("Entrada registrada com sucesso!")

def adicionar_saida():
    descricao = input("Descrição da saída: ")
    valor = float(input("Valor (R$): "))
    with SessionLocal() as session:
        nova_saida = Saida(descricao=descricao, valor=valor)
        session.add(nova_saida)
        session.commit()
        print("Saída registrada com sucesso!")

def listar_movimentacoes():
    with SessionLocal() as session:
        print("\nEntradas:")
        entradas = session.query(Entrada).all()
        for e in entradas:
            print(f"[{e.data.strftime('%d/%m/%Y')}] {e.descricao} - R$ {e.valor:.2f}")

        print("\nSaídas:")
        saidas = session.query(Saida).all()
        for s in saidas:
            print(f"[{s.data.strftime('%d/%m/%Y')}] {s.descricao} - R$ {s.valor:.2f}")

def ver_saldo():
    with SessionLocal() as session:
        total_entradas = sum(e.valor for e in session.query(Entrada).all())
        total_saidas = sum(s.valor for s in session.query(Saida).all())
        saldo = total_entradas - total_saidas
        print(f"\nSaldo total: R$ {saldo:.2f}")

def menu():
    while True:
        print("\n=== GESTOR FINANCEIRO ===")
        print("1. Adicionar entrada")
        print("2. Adicionar saída")
        print("3. Listar movimentações")
        print("4. Ver saldo")
        print("5. Sair")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            adicionar_entrada()
        elif opcao == "2":
            adicionar_saida()
        elif opcao == "3":
            listar_movimentacoes()
        elif opcao == "4":
            ver_saldo()
        elif opcao == "5":
            print("Encerrando o programa...")
            break
        else:
            print("Opção inválida. Tente novamente.")

menu()


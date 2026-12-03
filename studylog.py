"""StudyLog - menu, histórico e relatórios."""
import json
from datetime import date

import banco_estudos
import tempo

ARQ_RELATORIO = "relatorio_estudos.json"


def ler_texto(mensagem):
    while True:
        texto = input(mensagem).strip()
        if texto != "":
            return texto
        print("Não pode ficar vazio.")


def ler_inteiro(mensagem, minimo):
    while True:
        try:
            valor = int(input(mensagem).strip())
        except ValueError:
            print("Digite um número inteiro.")
            continue
        if valor < minimo:
            print(f"O valor mínimo é {minimo}.")
        else:
            return valor


def mostrar_catalogo(conn):
    for id, nome, area, meta in banco_estudos.listar_materias(conn):
        print(f"{id:>2}. {nome:<28} {area:<12} meta {tempo.formatar_duracao(meta)}/semana")


def mostrar_historico(conn, perfil):
    linhas = banco_estudos.historico(conn, perfil)
    if len(linhas) == 0:
        print("Você ainda não registrou nenhuma sessão.")
        return
    total = 0
    for data, nome, minutos in linhas:
        print(f"{data} | {nome} | {tempo.formatar_duracao(minutos)}")
        total = total + minutos
    print(f"Total: {tempo.formatar_duracao(total)} em {len(linhas)} sessão(ões)")


def exportar_relatorio(conn):
    top = banco_estudos.mais_estudadas(conn)
    perfis = banco_estudos.tempo_por_perfil(conn)
    relatorio = {
        "data_geracao": date.today().isoformat(),
        "ranking_disciplinas": [{"materia": n, "minutos": m, "tempo": tempo.formatar_duracao(m)}
                                for n, m in top],
        "resumo_por_estudante": [{"perfil": p, "minutos": m, "tempo": tempo.formatar_duracao(m)}
                                 for p, m in perfis],
    }
    with open(ARQ_RELATORIO, "w", encoding="utf-8") as f:
        json.dump(relatorio, f, ensure_ascii=False, indent=2)
    print(f"{ARQ_RELATORIO} gravado ({len(top)} matérias, {len(perfis)} perfis).")


def main():
    conn = banco_estudos.conectar()
    importadas = banco_estudos.importar_materias(conn)
    if importadas > 0:
        print(f"{importadas} matérias importadas de materias.json.")
    perfil = ler_texto("Nome do estudante: ")

    while True:
        print(f"===== STUDYLOG ({perfil}) =====")
        print("1 - Ver catálogo de matérias\n2 - Registrar sessão de estudo\n3 - Meu histórico")
        print("4 - Matérias mais estudadas\n5 - Tempo estudado por perfil")
        print("6 - Exportar relatório JSON\n7 - Trocar de perfil\n0 - Sair")
        opcao = input("Escolha: ").strip()

        if opcao == "1":
            mostrar_catalogo(conn)
        elif opcao == "2":
            id = ler_inteiro("Id da matéria: ", 1)
            minutos = ler_inteiro("Quantos minutos você estudou? ", 1)
            if banco_estudos.registrar(conn, perfil, id, minutos):
                print("Sessão registrada!")
            else:
                print("Não existe matéria com esse id.")
        elif opcao == "3":
            mostrar_historico(conn, perfil)
        elif opcao == "4":
            posicao = 1
            for nome, minutos in banco_estudos.mais_estudadas(conn):
                print(f"{posicao}º {nome} {tempo.formatar_duracao(minutos)}")
                posicao = posicao + 1
            if posicao == 1:
                print("Ninguém estudou nada ainda.")
        elif opcao == "5":
            linhas = banco_estudos.tempo_por_perfil(conn)
            for nome, minutos in linhas:
                print(f"{nome} {tempo.formatar_duracao(minutos)}")
            if len(linhas) == 0:
                print("Ninguém estudou nada ainda.")
        elif opcao == "6":
            exportar_relatorio(conn)
        elif opcao == "7":
            perfil = ler_texto("Nome do estudante: ")
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")
    conn.close()


if __name__ == "__main__":
    main()

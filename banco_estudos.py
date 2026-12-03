"""Banco de dados do StudyLog (SQLite)."""
import json
import sqlite3
from datetime import date


def conectar(arquivo="studylog.db"):
    conn = sqlite3.connect(arquivo)
    conn.execute("PRAGMA foreign_keys = ON")   # o banco passa a conferir a chave estrangeira
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS materias (
            id               INTEGER PRIMARY KEY,
            nome             TEXT NOT NULL,
            area             TEXT NOT NULL,
            meta_semanal_min INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessoes (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            perfil     TEXT NOT NULL,
            materia_id INTEGER NOT NULL REFERENCES materias(id),
            minutos    INTEGER NOT NULL CHECK (minutos > 0),
            data       TEXT NOT NULL
        );
    """)
    conn.commit()
    return conn


def importar_materias(conn, caminho="materias.json"):
    """Importa o JSON só se a tabela materias estiver vazia. Devolve quantas importou."""
    if conn.execute("SELECT COUNT(*) FROM materias").fetchone()[0] > 0:
        return 0
    with open(caminho, "r", encoding="utf-8") as f:
        materias = json.load(f)
    for m in materias:
        conn.execute(
            "INSERT INTO materias (id, nome, area, meta_semanal_min) VALUES (?, ?, ?, ?)",
            (m["id"], m["nome"], m["area"], m["meta_semanal_min"]))
    conn.commit()
    return len(materias)


def listar_materias(conn):
    return conn.execute(
        "SELECT id, nome, area, meta_semanal_min FROM materias ORDER BY id").fetchall()


def registrar(conn, perfil, materia_id, minutos, data=None):
    """Registra uma sessão. Devolve False se a matéria não existe."""
    if data is None:
        data = date.today().isoformat()
    try:
        conn.execute(
            "INSERT INTO sessoes (perfil, materia_id, minutos, data) VALUES (?, ?, ?, ?)",
            (perfil, materia_id, minutos, data))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def historico(conn, perfil):
    """(data, matéria, minutos), do mais recente para o mais antigo."""
    return conn.execute(
        "SELECT sessoes.data, materias.nome, sessoes.minutos "
        "FROM sessoes JOIN materias ON materias.id = sessoes.materia_id "
        "WHERE sessoes.perfil = ? "
        "ORDER BY sessoes.data DESC, sessoes.id DESC", (perfil,)).fetchall()


def mais_estudadas(conn, limite=5):
    """(matéria, minutos totais) de todos os perfis."""
    return conn.execute(
        "SELECT materias.nome, SUM(sessoes.minutos) AS total "
        "FROM sessoes JOIN materias ON materias.id = sessoes.materia_id "
        "GROUP BY materias.id ORDER BY total DESC, materias.nome LIMIT ?",
        (limite,)).fetchall()


def tempo_por_perfil(conn):
    """(perfil, minutos totais), de quem mais estudou para quem menos."""
    return conn.execute(
        "SELECT perfil, SUM(minutos) AS total FROM sessoes "
        "GROUP BY perfil ORDER BY total DESC, perfil").fetchall()

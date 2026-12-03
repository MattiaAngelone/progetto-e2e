"""App del progetto: una piccola API su PostgreSQL.
Tutta la configurazione arriva dalle variabili d'ambiente, tutti i log vanno su stdout."""
import logging
import os
import random
import time

import psycopg
from flask import Flask, jsonify, request

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("app")

app = Flask(__name__)
VERSIONE = os.environ.get("APP_VERSION", "dev")


def connetti():
    """Apre una connessione a PostgreSQL con i parametri presi dall'ambiente."""
    return psycopg.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ.get("DB_NAME", "app"),
        user=os.environ.get("DB_USER", "app"),
        password=os.environ.get("DB_PASSWORD", ""),
        connect_timeout=2,
    )


def prepara_tabella(conn):
    conn.execute(
        "CREATE TABLE IF NOT EXISTS items ("
        " id SERIAL PRIMARY KEY,"
        " name TEXT NOT NULL,"
        " created_at TIMESTAMPTZ DEFAULT now())"
    )


@app.get("/")
def home():
    return jsonify(app="progetto-e2e", versione=VERSIONE)


@app.get("/healthz")
def healthz():
    # Liveness: risponde se il processo è vivo. Non tocca il database.
    return jsonify(stato="vivo")


@app.get("/readyz")
def readyz():
    # Readiness: risponde 200 solo se il database è raggiungibile.
    try:
        with connetti() as conn:
            conn.execute("SELECT 1")
    except psycopg.Error as e:
        log.warning("readyz: database non raggiungibile: %s", e)
        return jsonify(stato="non pronto", motivo="database non raggiungibile"), 503
    return jsonify(stato="pronto")


@app.get("/api/items")
def lista_items():
    with connetti() as conn:
        prepara_tabella(conn)
        righe = conn.execute("SELECT id, name FROM items ORDER BY id").fetchall()
    return jsonify([{"id": r[0], "name": r[1]} for r in righe])


@app.post("/api/items")
def crea_item():
    dati = request.get_json(silent=True) or {}
    nome = dati.get("name")
    if not nome:
        return jsonify(errore="serve il campo name"), 400
    with connetti() as conn:
        prepara_tabella(conn)
        nuovo_id = conn.execute(
            "INSERT INTO items (name) VALUES (%s) RETURNING id", (nome,)
        ).fetchone()[0]
    log.info("creato l'item %s", nuovo_id)
    return jsonify(id=nuovo_id, name=nome), 201


@app.get("/api/slow")
def lenta():
    # Latenza a comando: per vedere p95 e p99 muoversi nelle dashboard.
    attesa = random.uniform(0.5, 2.0)
    time.sleep(attesa)
    return jsonify(attesa_secondi=round(attesa, 2))


@app.get("/api/error")
def errore():
    # Errore a comando: per far scattare l'alert del G11.
    log.error("errore generato apposta da /api/error")
    return jsonify(errore="errore simulato"), 500

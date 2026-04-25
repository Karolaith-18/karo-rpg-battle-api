from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import uuid
import random
import math

app = FastAPI(
    title="KARO RPG Battle - API",
    description="API REST para gestión de personajes y simulación de batallas en un juego de rol",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# MODELOS
# ─────────────────────────────────────────────

class CharacterCreate(BaseModel):
    nombre: str = Field(..., min_length=1, example="Arthas")
    color_piel: str = Field(..., example="pálido")
    raza: str = Field(..., example="Humano")
    fuerza: int = Field(..., ge=1, le=100, example=85)
    agilidad: int = Field(..., ge=1, le=100, example=60)
    magia: int = Field(..., ge=1, le=100, example=30)
    conocimiento: int = Field(..., ge=1, le=100, example=70)

class CharacterUpdate(BaseModel):
    nombre: Optional[str] = None
    color_piel: Optional[str] = None
    raza: Optional[str] = None
    fuerza: Optional[int] = Field(None, ge=1, le=100)
    agilidad: Optional[int] = Field(None, ge=1, le=100)
    magia: Optional[int] = Field(None, ge=1, le=100)
    conocimiento: Optional[int] = Field(None, ge=1, le=100)

class BattleRequest(BaseModel):
    personaje1_id: str
    personaje2_id: str

# ─────────────────────────────────────────────
# BASE DE DATOS EN MEMORIA
# ─────────────────────────────────────────────

db: dict = {}

# Personajes de ejemplo precargados
_defaults = [
    {"nombre": "Arthas", "color_piel": "pálido", "raza": "Humano no-muerto",
     "fuerza": 90, "agilidad": 55, "magia": 40, "conocimiento": 70},
    {"nombre": "Thrall", "color_piel": "verde", "raza": "Orco",
     "fuerza": 85, "agilidad": 65, "magia": 75, "conocimiento": 80},
    {"nombre": "Sylvanas", "color_piel": "gris", "raza": "Elfa no-muerta",
     "fuerza": 60, "agilidad": 95, "magia": 70, "conocimiento": 85},
]
for d in _defaults:
    _id = str(uuid.uuid4())
    db[_id] = {"id": _id, **d}


# ─────────────────────────────────────────────
# ENDPOINTS — CRUD PERSONAJES
# ─────────────────────────────────────────────

@app.post("/personajes", status_code=201, tags=["Personajes"])
def crear_personaje(data: CharacterCreate):
    """Crea un nuevo personaje."""
    pid = str(uuid.uuid4())
    personaje = {"id": pid, **data.dict()}
    db[pid] = personaje
    return {"mensaje": "Personaje creado exitosamente", "personaje": personaje}


@app.get("/personajes", tags=["Personajes"])
def listar_personajes():
    """Lista todos los personajes."""
    return {"total": len(db), "personajes": list(db.values())}


@app.get("/personajes/{pid}", tags=["Personajes"])
def obtener_personaje(pid: str):
    """Consulta un personaje por ID."""
    if pid not in db:
        raise HTTPException(status_code=404, detail="Personaje no encontrado")
    return db[pid]


@app.put("/personajes/{pid}", tags=["Personajes"])
def actualizar_personaje(pid: str, data: CharacterUpdate):
    """Actualiza los datos de un personaje."""
    if pid not in db:
        raise HTTPException(status_code=404, detail="Personaje no encontrado")
    updates = {k: v for k, v in data.dict().items() if v is not None}
    db[pid].update(updates)
    return {"mensaje": "Personaje actualizado", "personaje": db[pid]}


@app.delete("/personajes/{pid}", tags=["Personajes"])
def eliminar_personaje(pid: str):
    """Elimina un personaje."""
    if pid not in db:
        raise HTTPException(status_code=404, detail="Personaje no encontrado")
    eliminado = db.pop(pid)
    return {"mensaje": f"Personaje '{eliminado['nombre']}' eliminado exitosamente"}


# ─────────────────────────────────────────────
# ENDPOINT — SISTEMA DE BATALLAS
# ─────────────────────────────────────────────

def calcular_stats_combate(p: dict) -> dict:
    """
    Lógica de combate:
      • Poder físico  = Fuerza * 1.5  + Agilidad * 0.5  (daño base + velocidad de ataque)
      • Poder mágico  = Magia  * 1.8  + Conocimiento * 0.7 (daño mágico + amplificación)
      • Evasión       = Agilidad * 0.4  (% de esquivar ataques físicos)
      • Estrategia    = Conocimiento * 0.3  (bonus general)
      • Poder total   = max(físico, mágico) + Evasión + Estrategia + varianza aleatoria
    """
    fisico   = p["fuerza"] * 1.5 + p["agilidad"] * 0.5
    magico   = p["magia"]  * 1.8 + p["conocimiento"] * 0.7
    evasion  = p["agilidad"] * 0.4
    estrategia = p["conocimiento"] * 0.3
    base = max(fisico, magico) + evasion + estrategia
    estilo = "físico" if fisico >= magico else "mágico"
    varianza = random.uniform(0.9, 1.1)   # ±10 % de azar
    total = round(base * varianza, 2)
    return {
        "poder_fisico": round(fisico, 2),
        "poder_magico": round(magico, 2),
        "evasion": round(evasion, 2),
        "estrategia": round(estrategia, 2),
        "estilo_combate": estilo,
        "puntaje_final": total,
    }


@app.post("/batalla", tags=["Batallas"])
def simular_batalla(req: BattleRequest):
    """
    Simula una batalla entre dos personajes.
    Recibe los IDs de ambos personajes y retorna un resumen detallado del combate.
    """
    if req.personaje1_id not in db:
        raise HTTPException(status_code=404, detail=f"Personaje 1 (id={req.personaje1_id}) no encontrado")
    if req.personaje2_id not in db:
        raise HTTPException(status_code=404, detail=f"Personaje 2 (id={req.personaje2_id}) no encontrado")
    if req.personaje1_id == req.personaje2_id:
        raise HTTPException(status_code=400, detail="Un personaje no puede luchar contra sí mismo")

    p1 = db[req.personaje1_id]
    p2 = db[req.personaje2_id]

    stats1 = calcular_stats_combate(p1)
    stats2 = calcular_stats_combate(p2)

    diferencia = abs(stats1["puntaje_final"] - stats2["puntaje_final"])
    if stats1["puntaje_final"] > stats2["puntaje_final"]:
        ganador, perdedor = p1, p2
        stats_ganador, stats_perdedor = stats1, stats2
    elif stats2["puntaje_final"] > stats1["puntaje_final"]:
        ganador, perdedor = p2, p1
        stats_ganador, stats_perdedor = stats2, stats1
    else:
        # Empate exacto (muy improbable por la varianza)
        return {
            "resultado": "EMPATE",
            "resumen": "¡Ambos guerreros caen al mismo tiempo! La batalla termina en empate.",
            "personaje1": {"personaje": p1, "stats": stats1},
            "personaje2": {"personaje": p2, "stats": stats2},
        }

    margen = "ajustada" if diferencia < 20 else ("clara" if diferencia < 60 else "aplastante")
    resumen = (
        f"⚔️  {ganador['nombre']} ({ganador['raza']}) venció a {perdedor['nombre']} "
        f"({perdedor['raza']}) en una victoria {margen}. "
        f"{ganador['nombre']} utilizó un estilo de combate {stats_ganador['estilo_combate']} "
        f"con un puntaje de {stats_ganador['puntaje_final']} "
        f"frente a {stats_perdedor['puntaje_final']} del oponente."
    )

    return {
        "resultado": "VICTORIA",
        "ganador": {
            "personaje": ganador,
            "stats_combate": stats_ganador,
        },
        "perdedor": {
            "personaje": perdedor,
            "stats_combate": stats_perdedor,
        },
        "diferencia_puntaje": round(diferencia, 2),
        "tipo_victoria": margen,
        "resumen": resumen,
    }


# ─────────────────────────────────────────────
# RAÍZ
# ─────────────────────────────────────────────

@app.get("/", tags=["Info"])
def root():
    return {
        "api": "RPG Battle API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "personajes": {
                "POST /personajes": "Crear personaje",
                "GET /personajes": "Listar personajes",
                "GET /personajes/{id}": "Obtener personaje",
                "PUT /personajes/{id}": "Actualizar personaje",
                "DELETE /personajes/{id}": "Eliminar personaje",
            },
            "batallas": {
                "POST /batalla": "Simular batalla entre dos personajes"
            }
        }
    }

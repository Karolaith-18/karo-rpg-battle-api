# KARO RPG Battle - API

API REST desarrollada con **FastAPI (Python)** para gestionar personajes de un juego de rol y simular batallas entre ellos.

---

## 🚀 Instalación y arranque

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Iniciar el servidor
uvicorn main:app --reload --port 8000
```

La API estará disponible en `http://localhost:8000`  
Documentación interactiva (Swagger): `http://localhost:8000/docs`

---

## 📋 Endpoints

### Personajes — CRUD

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/personajes` | Crear un personaje |
| GET | `/personajes` | Listar todos los personajes |
| GET | `/personajes/{id}` | Obtener personaje por ID |
| PUT | `/personajes/{id}` | Actualizar personaje |
| DELETE | `/personajes/{id}` | Eliminar personaje |

### Batallas

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/batalla` | Simular batalla entre dos personajes |

---

## 🧙 Modelo de Personaje

```json
{
  "nombre": "Arthas",
  "color_piel": "pálido",
  "raza": "Humano no-muerto",
  "fuerza": 90,
  "agilidad": 55,
  "magia": 40,
  "conocimiento": 70
}
```

Todos los atributos numéricos (fuerza, agilidad, magia, conocimiento) van de **1 a 100**.

---

## ⚔️ Lógica de Combate

El sistema calcula un **puntaje de combate** para cada personaje usando:

| Estadística | Fórmula | Influencia |
|------------|---------|-----------|
| Poder físico | `Fuerza × 1.5 + Agilidad × 0.5` | Daño base y velocidad |
| Poder mágico | `Magia × 1.8 + Conocimiento × 0.7` | Daño mágico amplificado |
| Evasión | `Agilidad × 0.4` | % de esquivar ataques |
| Estrategia | `Conocimiento × 0.3` | Bonus general de combate |
| **Puntaje final** | `max(físico, mágico) + evasión + estrategia × varianza(±10%)` | **Decide el ganador** |

La varianza del ±10% garantiza que batallas reñidas sean impredecibles.

**Tipo de victoria:**
- **Ajustada**: diferencia < 20 puntos
- **Clara**: diferencia entre 20 y 60 puntos  
- **Aplastante**: diferencia > 60 puntos

---

## 📝 Ejemplos de uso

### Crear personaje
```bash
curl -X POST http://localhost:8000/personajes \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "Gandalf",
    "color_piel": "blanco",
    "raza": "Mago",
    "fuerza": 50,
    "agilidad": 60,
    "magia": 99,
    "conocimiento": 95
  }'
```

### Simular batalla
```bash
curl -X POST http://localhost:8000/batalla \
  -H "Content-Type: application/json" \
  -d '{
    "personaje1_id": "<id_personaje_1>",
    "personaje2_id": "<id_personaje_2>"
  }'
```

### Respuesta de batalla
```json
{
  "resultado": "VICTORIA",
  "ganador": {
    "personaje": { "nombre": "Gandalf", "raza": "Mago", ... },
    "stats_combate": {
      "poder_fisico": 105.0,
      "poder_magico": 244.7,
      "evasion": 24.0,
      "estrategia": 28.5,
      "estilo_combate": "mágico",
      "puntaje_final": 302.4
    }
  },
  "perdedor": { ... },
  "diferencia_puntaje": 87.3,
  "tipo_victoria": "aplastante",
  "resumen": "⚔️ Gandalf (Mago) venció a Arthas (Humano no-muerto) en una victoria aplastante..."
}
```

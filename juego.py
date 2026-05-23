#!/usr/bin/env python3
import random
import json
import os
import time

RANKING_FILE = os.path.join(os.path.dirname(__file__), "ranking.json")

DIFICULTADES = {
    "1": ("Fácil",    1,  50,  7),
    "2": ("Normal",   1, 100,  8),
    "3": ("Difícil",  1, 500, 10),
}

COMENTARIOS_FRIO = [
    "Estás más frío que un helado en enero. ❄️",
    "Ártico. Necesitas un abrigo. 🧊",
    "¿Estás seguro de que quieres seguir así? ☃️",
    "Lejanísimo. El número te manda saludos desde el otro lado del mapa. 📍",
]

COMENTARIOS_TIBIO = [
    "Tibio... como el café que olvidaste. ☕",
    "No está mal, no está bien. Eres un término medio. 🙄",
    "Hmm, vas por buen camino pero sin prisa. 🐢",
    "Mejorando... lentamente. Como el tráfico. 🚗",
]

COMENTARIOS_CALIENTE = [
    "¡Caliente! ¡Casi casi! 🔥",
    "¡Eso quema! Te estás acercando. 🌶️",
    "¡Fuego! ¡Sigue así! 🚒",
    "¡Ardiendo! Un poco más. 🔥🔥",
]

COMENTARIOS_FALLO_LIMITE = [
    "Se acabaron los intentos. El número era {n}. 😬 Otro día será.",
    "Game over. Era el {n}. No te preocupes, nadie gana a la primera... bueno, algunos sí. 😅",
    "¡{n}! Ahí estaba. Tan cerca y tan lejos. 🫠",
]

COMENTARIOS_VICTORIA = [
    "¡¡CORRECTO!! 🎉 ¡Lo lograste en {i} intentos!",
    "¡Exacto! 🥳 {i} intentos. ¡Nada mal!",
    "¡BOOM! 💥 ¡Ese es! {i} intentos.",
]

def color(text, code):
    return f"\033[{code}m{text}\033[0m"

def bold(text):     return color(text, "1")
def cyan(text):     return color(text, "96")
def yellow(text):   return color(text, "93")
def green(text):    return color(text, "92")
def red(text):      return color(text, "91")
def magenta(text):  return color(text, "95")
def dim(text):      return color(text, "2")

def cargar_ranking():
    if os.path.exists(RANKING_FILE):
        with open(RANKING_FILE) as f:
            return json.load(f)
    return {}

def guardar_ranking(ranking):
    with open(RANKING_FILE, "w") as f:
        json.dump(ranking, f, indent=2, ensure_ascii=False)

def mostrar_ranking(ranking):
    if not ranking:
        print(dim("  (aún no hay puntuaciones guardadas)"))
        return
    print(bold(cyan("  🏆 Mejores puntuaciones (menos intentos = mejor):")))
    for nivel, datos in sorted(ranking.items()):
        nombre = datos["nombre"]
        intentos = datos["intentos"]
        fecha = datos.get("fecha", "")
        print(f"    {yellow(nivel):20s}  {nombre:15s}  {intentos} intentos  {dim(fecha)}")

def distancia_relativa(guess, secreto, minimo, maximo):
    rango = maximo - minimo
    return abs(guess - secreto) / rango

def comentario(guess, secreto, minimo, maximo):
    d = distancia_relativa(guess, secreto, minimo, maximo)
    if d > 0.4:
        return random.choice(COMENTARIOS_FRIO)
    elif d > 0.15:
        return random.choice(COMENTARIOS_TIBIO)
    else:
        return random.choice(COMENTARIOS_CALIENTE)

def pedir_nombre():
    nombre = input(bold("  ¿Cómo te llamas? ") + dim("(enter para 'Anónimo') ")).strip()
    return nombre or "Anónimo"

def pedir_dificultad():
    print()
    print(bold("  Elige dificultad:"))
    for k, (nombre, mn, mx, intentos) in DIFICULTADES.items():
        print(f"    {cyan(k)}) {nombre:10s}  {dim(f'del {mn} al {mx}, máx {intentos} intentos')}")
    print()
    while True:
        op = input(bold("  Opción: ")).strip()
        if op in DIFICULTADES:
            return DIFICULTADES[op]
        print(red("  Opción inválida. Elige 1, 2 o 3."))

def jugar(nombre, nivel_nombre, minimo, maximo, max_intentos):
    secreto = random.randint(minimo, maximo)
    intentos = 0
    historial = []

    print()
    print(f"  Estoy pensando un número entre {bold(str(minimo))} y {bold(str(maximo))}.")
    print(f"  Tienes {bold(str(max_intentos))} intentos. ¡Buena suerte, {cyan(nombre)}!")
    print()

    while intentos < max_intentos:
        restantes = max_intentos - intentos
        sufijo = "intento" if restantes == 1 else "intentos"
        prompt = bold(f"  [{restantes} {sufijo} restantes] Tu número: ")

        try:
            raw = input(prompt).strip()
            if not raw:
                continue
            guess = int(raw)
        except ValueError:
            print(yellow("  Eso no es un número. Intenta de nuevo."))
            continue

        if guess < minimo or guess > maximo:
            print(yellow(f"  Fuera de rango. El número está entre {minimo} y {maximo}."))
            continue

        intentos += 1
        historial.append(guess)

        if guess == secreto:
            msg = random.choice(COMENTARIOS_VICTORIA).format(i=intentos)
            print()
            print(green(f"  {msg}"))
            print()
            return intentos, True

        direccion = "Sube ⬆️" if guess < secreto else "Baja ⬇️"
        pista = comentario(guess, secreto, minimo, maximo)
        print(f"  {pista}  {dim(direccion)}")
        print()

    msg = random.choice(COMENTARIOS_FALLO_LIMITE).format(n=secreto)
    print()
    print(red(f"  {msg}"))
    print()
    return intentos, False

def actualizar_ranking(ranking, nivel_nombre, nombre, intentos):
    clave = nivel_nombre
    if clave not in ranking or ranking[clave]["intentos"] > intentos:
        ranking[clave] = {
            "nombre": nombre,
            "intentos": intentos,
            "fecha": time.strftime("%Y-%m-%d"),
        }
        guardar_ranking(ranking)
        print(green(f"  ¡Nuevo récord para {bold(nivel_nombre)}! Guardado. 🏅"))
    else:
        prev = ranking[clave]["intentos"]
        print(dim(f"  Récord actual en {nivel_nombre}: {ranking[clave]['nombre']} con {prev} intentos."))

def main():
    print()
    print(bold(magenta("  ╔══════════════════════════════╗")))
    print(bold(magenta("  ║   🎯  ADIVINA EL NÚMERO  🎯   ║")))
    print(bold(magenta("  ╚══════════════════════════════╝")))
    print()

    ranking = cargar_ranking()
    mostrar_ranking(ranking)
    print()

    nombre = pedir_nombre()
    nivel_nombre, minimo, maximo, max_intentos = pedir_dificultad()

    intentos, ganaste = jugar(nombre, nivel_nombre, minimo, maximo, max_intentos)

    if ganaste:
        actualizar_ranking(ranking, nivel_nombre, nombre, intentos)

    print()
    while True:
        otra = input(bold("  ¿Otra partida? ") + dim("[s/n]: ")).strip().lower()
        if otra in ("s", "si", "sí", "y", "yes"):
            print()
            nivel_nombre, minimo, maximo, max_intentos = pedir_dificultad()
            intentos, ganaste = jugar(nombre, nivel_nombre, minimo, maximo, max_intentos)
            if ganaste:
                actualizar_ranking(ranking, nivel_nombre, nombre, intentos)
            print()
        elif otra in ("n", "no"):
            print()
            print(bold("  ¡Hasta la próxima! 👋"))
            print()
            break
        else:
            print(yellow("  Responde 's' o 'n'."))

if __name__ == "__main__":
    main()

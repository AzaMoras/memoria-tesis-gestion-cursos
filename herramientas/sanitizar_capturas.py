"""Sanitiza las capturas de los recorridos de producción (19-20 dic 2026).

- Cubre con un bloque opaco las regiones con datos personales (correo de la cuenta de prueba).
- Añade una franja superior con la URL de la pestaña y la hora UTC registrada,
  porque la captura del panel del navegador no incluye la barra de direcciones.
Uso: python -I herramientas/sanitizar_capturas.py <carpeta-evidencias>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = "https://aulaverde.tech"
# archivo: (url, hora UTC, [regiones que se cubren (x0,y0,x1,y1)])
CAPTURAS = {
    "paso0-aviso.jpg": (BASE + "/aviso-de-privacidad", "2026-12-20 03:08:40", []),
    "paso1a-verificar-correo.jpg": (BASE + "/email/verify", "2026-12-20 03:10:42", [(238, 350, 703, 391)]),
    "paso1b-correo-verificado.jpg": (BASE + "/mi-cuenta", "2026-12-20 03:11:19", []),
    "paso2-sesion-iniciada.jpg": (BASE + "/mi-cuenta", "2026-12-20 03:16:11", []),
    "paso3a-catalogo.jpg": (BASE + "/cursos", "2026-12-20 03:16:20", []),
    "paso3b-curso.jpg": (BASE + "/cursos/1", "2026-12-20 03:16:31", []),
    "paso4-reserva.jpg": (BASE + "/mis-cursos/3/pago-simulado", "2026-12-20 03:16:53", []),
    "paso5-pago-simulado.jpg": (BASE + "/mis-cursos/3/pago-simulado", "2026-12-20 03:17:11", []),
    "paso6-aula-no-disponible.jpg": (BASE + "/mis-cursos", "2026-12-20 03:17:25", []),
    "paso4b-inscripcion-gratuita.jpg": (BASE + "/mis-cursos", "2026-12-20 03:18:33", []),
    "paso6a-aula.jpg": (BASE + "/mis-cursos/4/aula", "2026-12-20 03:18:42", []),
    "paso6b-material-tarjeta.jpg": (BASE + "/mis-cursos/4/aula", "2026-12-20 03:18:56", []),
    "paso6c-material-abierto.jpg": ("https://ubuntu.com/tutorials/command-line-for-beginners", "2026-12-20 03:19:19", []),
    "paso7-sin-constancia.jpg": (BASE + "/mis-cursos", "2026-12-20 03:19:52", []),
}


def fuente(tam):
    for nombre in ("C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/arial.ttf"):
        try:
            return ImageFont.truetype(nombre, tam)
        except OSError:
            continue
    return ImageFont.load_default()


def main(carpeta):
    raiz = Path(carpeta)
    origen, destino = raiz / "originales", raiz / "sanitizadas"
    destino.mkdir(exist_ok=True)
    f1, f2 = fuente(20), fuente(15)
    for nombre, (url, hora, regiones) in CAPTURAS.items():
        img = Image.open(origen / nombre).convert("RGB")
        for caja in regiones:
            d = ImageDraw.Draw(img)
            d.rectangle(caja, fill=(0, 0, 0))
            d.text((caja[0] + 12, caja[1] + 8), "[correo de la cuenta de prueba]", fill=(255, 255, 255), font=f1)
        alto = 64
        lienzo = Image.new("RGB", (img.width, img.height + alto), (245, 245, 245))
        d = ImageDraw.Draw(lienzo)
        d.text((12, 8), "URL: " + url, fill=(20, 20, 20), font=f1)
        d.text((12, 38), "Hora de registro: " + hora + " UTC  ·  franja añadida (el panel no muestra la barra de direcciones)",
               fill=(70, 70, 70), font=f2)
        d.line((0, alto - 1, img.width, alto - 1), fill=(160, 160, 160), width=2)
        lienzo.paste(img, (0, alto))
        lienzo.save(destino / nombre.replace(".jpg", ".png"), optimize=True)
        print("sanitizada:", nombre)


if __name__ == "__main__":
    main(sys.argv[1])

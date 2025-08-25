
# -*- coding: utf-8 -*-
import pygame
import sys
import random
import os

ANCHO, ALTO = 800, 600
FPS = 60

CARRETERA_ANCHO = 420
CARRETERA_X = (ANCHO - CARRETERA_ANCHO) // 2
BORDE_IZQ = CARRETERA_X + 10
BORDE_DER = CARRETERA_X + CARRETERA_ANCHO - 10

COLOR_FONDO = (34, 139, 34)
COLOR_ASFALTO = (50, 50, 50)
COLOR_BORDE = (230, 230, 230)
COLOR_TEXTO = (20, 20, 20)
COLOR_UI = (255, 255, 255)

BASE_DIR = os.path.dirname(__file__)
ASSETS = os.path.join(BASE_DIR, "assets")
SCORES_FILE = os.path.join(BASE_DIR, "puntuaciones.txt")

def clamp(v, vmin, vmax):
    return max(vmin, min(v, vmax))

def cargar_imagen(nombre, escala_ancho=None, escala_alto=None, girar_grados=None):
    ruta = os.path.join(ASSETS, nombre)
    img = pygame.image.load(ruta).convert_alpha()
    if escala_ancho or escala_alto:
        img = pygame.transform.smoothscale(img, (escala_ancho, escala_alto))
    if girar_grados:
        img = pygame.transform.rotate(img, girar_grados)
    return img

class Jugador(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.base_w, self.base_h = 70, 120
        self.image = cargar_imagen("carro.png", self.base_w, self.base_h)
        self.rect = self.image.get_rect(midbottom=(ANCHO // 2, ALTO - 30))
        self.velocidad = 8

    def update(self, teclas):
        dx = (teclas[pygame.K_RIGHT] or teclas[pygame.K_d]) - (teclas[pygame.K_LEFT] or teclas[pygame.K_a])
        self.rect.x += dx * self.velocidad
        self.rect.left = clamp(self.rect.left, BORDE_IZQ, BORDE_DER - self.rect.width)

class Objeto(pygame.sprite.Sprite):
    def __init__(self, tipo="dinero", velocidad=4):
        super().__init__()
        self.tipo = tipo
        self.velocidad = velocidad
        if tipo == "dinero":
            self.image = cargar_imagen("dinero.png", 48, 48)
        else:
            self.image = cargar_imagen("camioneta.png", 70, 120)
        x = random.randint(BORDE_IZQ, BORDE_DER - (self.image.get_width()))
        self.rect = self.image.get_rect(midtop=(x, -self.image.get_height()))

    def update(self):
        self.rect.y += self.velocidad
        if self.rect.top > ALTO + 40:
            self.kill()

class Carretera:
    def __init__(self):
        self.lineas = []
        self.vel_lineas = 8
        self.linea_ancho = 10
        self.linea_alto = 40
        self.separacion = 60
        self.cols_x = [CARRETERA_X + CARRETERA_ANCHO // 2 - 60, CARRETERA_X + CARRETERA_ANCHO // 2 + 60]
        y = -200
        while y < ALTO + 200:
            for cx in self.cols_x:
                self.lineas.append(pygame.Rect(cx, y, self.linea_ancho, self.linea_alto))
            y += self.linea_alto + self.separacion

    def dibujar(self, surface):
        surface.fill(COLOR_FONDO)
        pygame.draw.rect(surface, COLOR_ASFALTO, (CARRETERA_X, 0, CARRETERA_ANCHO, ALTO))
        pygame.draw.rect(surface, COLOR_BORDE, (CARRETERA_X, 0, 6, ALTO))
        pygame.draw.rect(surface, COLOR_BORDE, (CARRETERA_X + CARRETERA_ANCHO - 6, 0, 6, ALTO))
        for r in self.lineas:
            pygame.draw.rect(surface, COLOR_UI, r)

    def actualizar(self):
        for r in self.lineas:
            r.y += self.vel_lineas
        for r in self.lineas:
            if r.top > ALTO:
                r.y = min([l.y for l in self.lineas]) - (self.linea_alto + self.separacion)

class Juego:
    def __init__(self, nombre_jugador):
        pygame.init()
        pygame.display.set_caption("Juego del Carro")
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        self.reloj = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 32)
        self.font_big = pygame.font.SysFont(None, 64)
        self.nombre = nombre_jugador
        self.puntos = 0
        self.nivel = 1
        self.obj_vel = 5
        self.carretera = Carretera()
        self.jugador = Jugador()
        self.grupo_jugador = pygame.sprite.GroupSingle(self.jugador)
        self.objetos = pygame.sprite.Group()
        self.enemigos = pygame.sprite.Group()
        self.spawn_dinero_cd = 350
        self.spawn_enemigo_cd = 700
        self.ultimo_dinero = 0
        self.ultimo_enemigo = 0
        self.corriendo = True

    def spawn_dinero(self, ahora):
        if ahora - self.ultimo_dinero >= self.spawn_dinero_cd:
            self.objetos.add(Objeto("dinero", velocidad=self.obj_vel))
            self.ultimo_dinero = ahora

    def spawn_enemigo(self, ahora):
        if ahora - self.ultimo_enemigo >= self.spawn_enemigo_cd:
            self.enemigos.add(Objeto("enemigo", velocidad=self.obj_vel))
            self.ultimo_enemigo = ahora

    def subir_dificultad(self):
        if self.puntos // 100 + 1 > self.nivel:
            self.nivel += 1
            self.obj_vel += 1
            self.carretera.vel_lineas = min(self.carretera.vel_lineas + 1, 20)
            self.spawn_dinero_cd = max(200, int(self.spawn_dinero_cd * 0.92))
            self.spawn_enemigo_cd = max(380, int(self.spawn_enemigo_cd * 0.92))

    def bucle(self):
        while self.corriendo:
            self.reloj.tick(FPS)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            teclas = pygame.key.get_pressed()
            self.grupo_jugador.sprite.update(teclas)
            ahora = pygame.time.get_ticks()
            self.spawn_dinero(ahora)
            self.spawn_enemigo(ahora)
            self.objetos.update()
            self.enemigos.update()
            recogidos = pygame.sprite.spritecollide(self.grupo_jugador.sprite, self.objetos, dokill=True)
            if recogidos:
                self.puntos += 10 * len(recogidos)
                self.subir_dificultad()
            if pygame.sprite.spritecollideany(self.grupo_jugador.sprite, self.enemigos):
                self.corriendo = False
            self.carretera.actualizar()
            self.carretera.dibujar(self.pantalla)
            self.objetos.draw(self.pantalla)
            self.enemigos.draw(self.pantalla)
            self.grupo_jugador.draw(self.pantalla)
            txt = self.font.render(f"Puntos: {self.puntos}   Nivel: {self.nivel}", True, COLOR_TEXTO)
            self.pantalla.blit(txt, (12, 10))
            pygame.display.flip()
        self.game_over()

    def guardar_puntuacion(self):
        try:
            with open(SCORES_FILE, "a", encoding="utf-8") as f:
                f.write(f"{self.nombre}:{self.puntos}\n")
        except Exception:
            pass

    def obtener_record(self):
        try:
            with open(SCORES_FILE, "r", encoding="utf-8") as f:
                scores = [int(line.split(":")[1]) for line in f if ":" in line]
            return max(scores) if scores else 0
        except Exception:
            return 0

    def obtener_top5(self):
        try:
            with open(SCORES_FILE, "r", encoding="utf-8") as f:
                datos = [line.strip().split(":") for line in f if ":" in line]
            pares = [(n, int(p)) for n, p in datos]
            pares.sort(key=lambda x: x[1], reverse=True)
            return pares[:5]
        except Exception:
            return []

    def game_over(self):
        self.guardar_puntuacion()
        record = self.obtener_record()
        top = self.obtener_top5()
        carro_img = cargar_imagen("carro.png", 70, 120)
        enemigo_img = cargar_imagen("camioneta.png", 70, 120)
        dinero_img = cargar_imagen("dinero.png", 48, 48)
        esperando = True
        while esperando:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_r:
                        esperando = False
                        nuevo = Juego(self.nombre)
                        nuevo.bucle()
                    elif e.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
            self.carretera.dibujar(self.pantalla)
            title = pygame.font.SysFont(None, 72).render("¡Perdiste!", True, COLOR_UI)
            self.pantalla.blit(title, title.get_rect(center=(ANCHO//2, 90)))
            info = self.font.render(f"Tu puntuación: {self.puntos}   Récord: {record}", True, COLOR_UI)
            self.pantalla.blit(info, info.get_rect(center=(ANCHO//2, 160)))
            self.pantalla.blit(carro_img, carro_img.get_rect(center=(ANCHO//2 - 120, 210)))
            self.pantalla.blit(enemigo_img, enemigo_img.get_rect(center=(ANCHO//2, 210)))
            self.pantalla.blit(dinero_img, dinero_img.get_rect(center=(ANCHO//2 + 120, 230)))
            y = 320
            self.pantalla.blit(self.font.render("Top 5:", True, COLOR_UI), (ANCHO//2 - 150, y))
            y += 10
            for i, (nom, sc) in enumerate(top, start=1):
                y += 28
                fila = self.font.render(f"{i}. {nom} - {sc}", True, COLOR_UI)
                self.pantalla.blit(fila, (ANCHO//2 - 150, y))
            help_txt = self.font.render("Presiona R para jugar de nuevo o ESC para salir", True, COLOR_UI)
            self.pantalla.blit(help_txt, help_txt.get_rect(center=(ANCHO//2, 520)))
            pygame.display.flip()

def menu_inicio():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Juego del Carro — Menú")
    reloj = pygame.time.Clock()
    font = pygame.font.SysFont(None, 36)
    font_big = pygame.font.SysFont(None, 56)
    nombre = ""
    escribiendo = True
    cursor_visible = True
    cursor_timer = 0
    carretera = Carretera()
    carro_img = cargar_imagen("carro.png", 70, 120)
    while escribiendo:
        dt = reloj.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN and nombre.strip():
                    escribiendo = False
                elif e.key == pygame.K_BACKSPACE:
                    nombre = nombre[:-1]
                else:
                    if len(nombre) < 15 and e.unicode.isprintable():
                        nombre += e.unicode
        cursor_timer += dt
        if cursor_timer > 400:
            cursor_visible = not cursor_visible
            cursor_timer = 0
        carretera.actualizar()
        carretera.dibujar(pantalla)
        t1 = font_big.render("Escribe tu nombre y presiona ENTER", True, COLOR_UI)
        pantalla.blit(t1, t1.get_rect(center=(ANCHO//2, 180)))
        pantalla.blit(carro_img, carro_img.get_rect(center=(ANCHO//2, 340)))
        mostrar = nombre + ("|" if cursor_visible else "")
        caja = pygame.Rect(ANCHO//2 - 200, 260, 400, 50)
        pygame.draw.rect(pantalla, (0,0,0), caja, border_radius=10)
        pygame.draw.rect(pantalla, COLOR_UI, caja.inflate(-4, -4), border_radius=10)
        txt = font.render(mostrar, True, (0,0,0))
        pantalla.blit(txt, txt.get_rect(midleft=(caja.x + 12, caja.centery)))
        pygame.display.flip()
    return nombre.strip()

if __name__ == "__main__":
    jugador = menu_inicio()
    juego = Juego(jugador)
    juego.bucle()

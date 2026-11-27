
import pygame  # pyright: ignore[reportMissingImports]
import sys
from pathlib import Path

pygame.init()

# Configuração da tela
LARGURA = 900
ALTURA = 600

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Street Racing 2D")

relogio = pygame.time.Clock()

# Cores
PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
VERMELHO = (220, 30, 30)
CINZA = (75, 75, 75)
VERDE = (30, 130, 30)

# Fontes
fonte = pygame.font.SysFont("Arial", 40)
fonte_menor = pygame.font.SysFont("Arial", 25)

if getattr(sys, "frozen", False):
    BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
else:
    BASE_DIR = Path(__file__).resolve().parent


def caminho_arquivo(pasta, arquivo):
    return BASE_DIR / pasta / arquivo

# Carregar efeitos sonoros
try:
    som_motor = pygame.mixer.Sound(
        str(caminho_arquivo("assets/sons", "motor.wav"))
    )
    som_colisao = pygame.mixer.Sound(
        str(caminho_arquivo("assets/sons", "colisao.wav"))
    )

    som_motor.set_volume(0.25)
    som_colisao.set_volume(0.8)
    print("Som do motor carregado!")
    print("Som de colisao carregado!")
except Exception as erro:
    print("Erro ao carregar audio:", erro)
    som_motor = None
    som_colisao = None

CAMINHO_CARRO = caminho_arquivo(
    "assets/imagens", "carro_jogador.png"
)

LARGURA_MAX_CARRO = 52
ALTURA_MAX_CARRO = 96


def carregar_sprite_carro(caminho):
    imagem = pygame.image.load(str(caminho)).convert_alpha()
    limites = imagem.get_bounding_rect()
    imagem = imagem.subsurface(limites).copy()

    escala = min(
        LARGURA_MAX_CARRO / imagem.get_width(),
        ALTURA_MAX_CARRO / imagem.get_height()
    )
    tamanho = (
        round(imagem.get_width() * escala),
        round(imagem.get_height() * escala)
    )
    return pygame.transform.smoothscale(imagem, tamanho)


# Carregar carro
try:
    carro = carregar_sprite_carro(CAMINHO_CARRO)
except:
    carro = pygame.Surface((45, 75))
    carro.fill(VERMELHO)

# Posição inicial do jogador
carro_x = (LARGURA - carro.get_width()) // 2
carro_y = ALTURA - carro.get_height() - 50

# Velocidade
velocidade = 5


# Carregar carro adversário
CAMINHO_INIMIGO = caminho_arquivo(
    "assets/imagens", "carro_inimigo.png"
)

try:
    carro_inimigo = carregar_sprite_carro(CAMINHO_INIMIGO)

except Exception as erro:
    print("Erro ao carregar inimigo:", erro)

    carro_inimigo = pygame.Surface((45, 75))
    carro_inimigo.fill((0, 0, 255))

# Posição do adversário
inimigo_x = 425
inimigo_y = -100

# Velocidade do adversário
velocidade_inimigo = 4

# Sistema de vidas
vidas = 3

# Sistema de voltas e pontuação
voltas = 0
pontuacao = 0
vitoria = False
TOTAL_VOLTAS = 50
    
# Controle da passagem pela linha de chegada
linha_y = 0

# Controle para evitar colisões repetidas
pode_colidir = True

# Estado de derrota
derrotado = False
# Estado do jogo
estado = "menu"
executando = True

# Animação da pista
movimento_pista = 0


def desenhar_menu():
    tela.fill(PRETO)

    titulo = fonte.render(
        "STREET RACING 2D", True, VERMELHO
    )

    tela.blit(titulo, (250, 100))

    opcoes = [
        "ENTER - Iniciar corrida",
        "ESC - Sair do jogo",
        "Setas - Controlar o carro",
        "Cuidado com os obstaculos!"
    ]

    for i, texto in enumerate(opcoes):
        imagem = fonte_menor.render(
            texto, True, BRANCO
        )
        tela.blit(imagem, (300, 260 + i * 45))


def desenhar_pista():
    global movimento_pista

    tela.fill(VERDE)

    # Estrada
    pygame.draw.rect(
        tela, CINZA, (250, 0, 400, ALTURA)
    )

    # Laterais da estrada
    pygame.draw.rect(
        tela, BRANCO, (250, 0, 8, ALTURA)
    )

    pygame.draw.rect(
        tela, BRANCO, (642, 0, 8, ALTURA)
    )

    # Faixas centrais em movimento
    movimento_pista += velocidade

    if movimento_pista >= 100:
        movimento_pista = 0

    for y in range(-100, ALTURA, 100):
        pygame.draw.rect(
            tela,
            BRANCO,
            (445, y + movimento_pista, 10, 50)
        )

    # Linha de chegada
    pygame.draw.rect(
        tela, BRANCO, (260, linha_y, 380, 12)
    )

    # Quadrados pretos da linha
    for x in range(260, 640, 40):
        pygame.draw.rect(
            tela, PRETO, (x, linha_y, 20, 12)
        )

def desenhar_jogo():
    global vidas, pode_colidir, derrotado
    global inimigo_y, inimigo_x
    global voltas, pontuacao, linha_y, vitoria

    # Movimentar linha de chegada
    linha_y += velocidade

    if linha_y >= ALTURA:
        linha_y = -100
        voltas += 1
        pontuacao += 100

    # Verificar vitória
    if voltas >= TOTAL_VOLTAS and not vitoria:
        vitoria = True
        if som_motor:
            som_motor.stop()

    desenhar_pista()
    tela.blit(carro, (carro_x, carro_y))

    inimigo_y += velocidade_inimigo

    if inimigo_y > ALTURA:
        inimigo_y = -100
        import random
        inimigo_x = random.choice([298, 425, 553])

    tela.blit(carro_inimigo, (inimigo_x, inimigo_y))

    retangulo_jogador = carro.get_rect(topleft=(carro_x, carro_y))
    retangulo_inimigo = carro_inimigo.get_rect(
        topleft=(inimigo_x, inimigo_y)
    )

    if retangulo_jogador.colliderect(retangulo_inimigo):
        if pode_colidir:
            vidas -= 1
            if som_colisao:
                som_colisao.play()
            pode_colidir = False
            inimigo_y = -150

            if vidas <= 0:
                derrotado = True
                if som_motor:
                    som_motor.stop()

    if inimigo_y < carro_y - 100:
        pode_colidir = True

    texto = fonte_menor.render("Velocidade: " + str(velocidade), True, BRANCO)
    texto_vidas = fonte_menor.render("Vidas: " + str(vidas), True, BRANCO)

    tela.blit(texto, (20, 20))
    tela.blit(texto_vidas, (20, 55))

    # Mostrar voltas e pontuação
    texto_voltas = fonte_menor.render(
        "Voltas: " + str(voltas) + "/" + str(TOTAL_VOLTAS),
        True, BRANCO
    )

    texto_pontos = fonte_menor.render(
        "Pontos: " + str(pontuacao),
        True, BRANCO
    )

    tela.blit(texto_voltas, (20, 90))
    tela.blit(texto_pontos, (20, 125))


def desenhar_derrota():
    tela.fill((20, 20, 20))

    titulo = fonte.render("VOCE PERDEU!", True, VERMELHO)
    reiniciar = fonte_menor.render("R - Jogar novamente", True, BRANCO)
    menu = fonte_menor.render("ESC - Voltar ao menu", True, BRANCO)

    tela.blit(titulo, (300, 180))
    tela.blit(reiniciar, (330, 300))
    tela.blit(menu, (330, 350))


def desenhar_vitoria():
    tela.fill((15, 70, 25))

    titulo = fonte.render(
        "PARABENS! VOCE VENCEU!",
        True, (255, 220, 0)
    )

    pontos = fonte_menor.render(
        "Pontuacao final: " + str(pontuacao),
        True, BRANCO
    )

    reiniciar = fonte_menor.render(
        "R - Jogar novamente",
        True, BRANCO
    )

    menu = fonte_menor.render(
        "ESC - Voltar ao menu",
        True, BRANCO
    )

    tela.blit(titulo, (170, 180))
    tela.blit(pontos, (330, 260))
    tela.blit(reiniciar, (330, 330))
    tela.blit(menu, (330, 380))


while executando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            executando = False

        elif evento.type == pygame.KEYDOWN:
            if estado == "menu":
                if evento.key == pygame.K_RETURN:
                    estado = "jogo"
                    if som_motor:
                        som_motor.play(loops=-1)
                elif evento.key == pygame.K_ESCAPE:
                    executando = False

            elif estado == "jogo":
                if vitoria:
                    if evento.key == pygame.K_r:
                        vidas = 3
                        voltas = 0
                        pontuacao = 0
                        vitoria = False
                        derrotado = False
                        inimigo_y = -100
                        carro_x = (LARGURA - carro.get_width()) // 2
                        linha_y = 0
                        pode_colidir = True
                        if som_motor:
                            som_motor.play(loops=-1)
                    elif evento.key == pygame.K_ESCAPE:
                        estado = "menu"
                        vidas = 3
                        voltas = 0
                        pontuacao = 0
                        vitoria = False
                        derrotado = False
                        linha_y = 0
                        if som_motor:
                            som_motor.stop()

                elif derrotado:
                    if evento.key == pygame.K_r:
                        vidas = 3
                        derrotado = False
                        inimigo_y = -100
                        carro_x = (LARGURA - carro.get_width()) // 2
                        pode_colidir = True
                        if som_motor:
                            som_motor.play(loops=-1)
                    elif evento.key == pygame.K_ESCAPE:
                        estado = "menu"
                        vidas = 3
                        derrotado = False
                        if som_motor:
                            som_motor.stop()
                elif evento.key == pygame.K_ESCAPE:
                    estado = "menu"
                    if som_motor:
                        som_motor.stop()

    if estado == "menu":
        desenhar_menu()

    elif estado == "jogo":
        if derrotado:
            desenhar_derrota()
        elif vitoria:
            desenhar_vitoria()
        else:
            teclas = pygame.key.get_pressed()

            if teclas[pygame.K_LEFT]:
                carro_x -= velocidade

            if teclas[pygame.K_RIGHT]:
                carro_x += velocidade

            if teclas[pygame.K_UP]:
                velocidade = min(12, velocidade + 0.1)

            if teclas[pygame.K_DOWN]:
                velocidade = max(2, velocidade - 0.1)

            carro_x = max(258, min(642 - carro.get_width(), carro_x))
            desenhar_jogo()

    pygame.display.flip()
    relogio.tick(60)

pygame.quit()
sys.exit()
   
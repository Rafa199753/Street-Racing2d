
import pygame
import os
import traceback

print("Iniciando TESTE DE AUDIO...")

def tocar_som(som, nome):
    print(f"TOCANDO {nome}...")
    canal = som.play()
    pygame.time.wait(3000)
    return canal

try:
    pygame.mixer.pre_init(
        frequency=44100,
        size=-16,
        channels=2,
        buffer=512
    )

    pygame.init()
    pygame.mixer.init()

    print("Pygame inicializado!")

    pasta = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "assets",
        "sons"
    )

    arquivo_motor = os.path.join(pasta, "motor.wav")
    arquivo_colisao = os.path.join(pasta, "colisao.wav")

    print("Pasta de sons:", pasta)

    print("Motor encontrado:", os.path.exists(arquivo_motor))
    print("Colisao encontrada:", os.path.exists(arquivo_colisao))

    if not os.path.exists(arquivo_motor):
        raise FileNotFoundError("Arquivo motor.wav nao encontrado!")

    if not os.path.exists(arquivo_colisao):
        raise FileNotFoundError("Arquivo colisao.wav nao encontrado!")

    motor = pygame.mixer.Sound(arquivo_motor)
    colisao = pygame.mixer.Sound(arquivo_colisao)

    print("Os dois arquivos foram carregados!")

    tocar_som(motor, "MOTOR")
    tocar_som(colisao, "COLISAO")

    print("TESTE FINALIZADO!")

except Exception:
    print("ERRO ENCONTRADO:")
    traceback.print_exc()

finally:
    pygame.quit()
    input("Pressione ENTER para fechar...")
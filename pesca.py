import pyautogui
import cv2
import numpy as np
import time
import random


def find_image_on_screen(image_path, confidence=0.8):
    """Encontra a posição de uma imagem na tela."""
    screen = pyautogui.screenshot()
    screen = np.array(screen)
    screen = cv2.cvtColor(screen, cv2.COLOR_RGB2BGR)

    img = cv2.imread(image_path)
    result = cv2.matchTemplate(screen, img, cv2.TM_CCOEFF_NORMED)

    locations = np.where(result >= confidence)
    locations = list(zip(*locations[::-1]))  # (x, y) coordinates

    return locations


def click_right_button(x, y):
    """Clica com o botão direito no ponto (x, y)."""
    pyautogui.rightClick(x, y)


def click_left_button(x, y):
    """Clica com o botão esquerdo no ponto (x, y)."""
    pyautogui.click(x, y)


def main():
    # Caminho das imagens da vara de pescar e da água
    fishing_rod_image = "vara_de_pescar.png"  # Substitua pelo caminho da imagem da vara de pescar
    water_image = "agua_tibia.png"  # Substitua pelo caminho da imagem da água

    while True:
        # Encontra a vara de pescar na tela
        vara_positions = find_image_on_screen(fishing_rod_image)

        if vara_positions:
            # Clica com o botão direito no centro da vara de pescar
            vara_x, vara_y = vara_positions[0]  # Pega a primeira posição
            vara_width, vara_height = cv2.imread(fishing_rod_image).shape[1], cv2.imread(fishing_rod_image).shape[0]
            vara_center_x = vara_x + vara_width // 2
            vara_center_y = vara_y + vara_height // 2
            click_right_button(vara_center_x, vara_center_y)
            print("Clicou com o botão direito na vara de pescar.")

        # Mapeia as áreas de água na tela
        water_positions = find_image_on_screen(water_image)

        if water_positions:
            # Escolhe uma posição aleatória entre as áreas de água encontradas
            random_water_position = random.choice(water_positions)
            water_x, water_y = random_water_position
            click_left_button(water_x, water_y)
            print("Clicou aleatoriamente em uma área de água.")

        # Espera um tempo antes de repetir o processo, dobrando a velocidade (reduzindo para 1 segundo)
        time.sleep(1)


if __name__ == "__main__":
    main()

"""
Action handler for executing commands in the emulator
"""

import time
import random
import numpy as np
import cv2
from typing import Tuple, Optional, List
from loguru import logger
from pymemuc import PyMemuc


class ActionHandler:
    """
    Gerencia todas as ações do bot no emulador

    Responsável por:
    - Captura de screenshots
    - Toques na tela
    - Swipes e gestos
    - Ações específicas do jogo (movimento, tiro, etc.)
    """

    def __init__(self, memuc: PyMemuc, vm_index: int):
        """
        Inicializa o handler de ações

        Args:
            memuc: Instância do PyMemuc
            vm_index: Índice da VM
        """
        self.memuc = memuc
        self.vm_index = vm_index

        # Coordenadas padrão (1080x1920 - ajuste conforme seu emulador)
        self.screen_width = 1080
        self.screen_height = 1920

        # Coordenadas de controles (ajustar conforme o jogo)
        self.joystick_center = (200, 1600)
        self.shoot_button = (880, 1600)
        self.skill_buttons = [
            (880, 1400),  # Skill 1
            (880, 1250),  # Skill 2
            (880, 1100),  # Skill 3
        ]

        logger.info("ActionHandler inicializado")

    def take_screenshot(self) -> Optional[np.ndarray]:
        """
        Captura screenshot do emulador

        Returns:
            Imagem como array numpy ou None se falhar
        """
        try:
            # pymemuc salva screenshot em arquivo temporário
            screenshot_path = f"temp_screenshot_{self.vm_index}.png"

            # Captura screenshot
            self.memuc.trigger_keystroke(
                self.vm_index,
                "screenshot"
            )

            time.sleep(0.3)  # Aguarda salvamento

            # Lê a imagem
            img = cv2.imread(screenshot_path)

            if img is not None:
                # Remove arquivo temporário
                import os
                try:
                    os.remove(screenshot_path)
                except:
                    pass

                return img

            return None

        except Exception as e:
            logger.error(f"Erro ao capturar screenshot: {e}")
            return None

    def tap(self, x: int, y: int, duration: int = 100):
        """
        Simula toque na tela

        Args:
            x: Coordenada X
            y: Coordenada Y
            duration: Duração do toque em ms
        """
        try:
            # Adiciona variação aleatória para parecer mais humano
            x_var = x + random.randint(-5, 5)
            y_var = y + random.randint(-5, 5)

            self.memuc.tap(self.vm_index, x_var, y_var)
            logger.debug(f"Tap em ({x_var}, {y_var})")

            time.sleep(duration / 1000.0)

        except Exception as e:
            logger.error(f"Erro ao executar tap: {e}")

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration: int = 500):
        """
        Simula swipe na tela

        Args:
            x1, y1: Coordenadas iniciais
            x2, y2: Coordenadas finais
            duration: Duração do swipe em ms
        """
        try:
            self.memuc.swipe(self.vm_index, x1, y1, x2, y2, duration)
            logger.debug(f"Swipe de ({x1}, {y1}) para ({x2}, {y2})")

            time.sleep(duration / 1000.0)

        except Exception as e:
            logger.error(f"Erro ao executar swipe: {e}")

    def long_press(self, x: int, y: int, duration: int = 1000):
        """
        Simula pressão longa na tela

        Args:
            x: Coordenada X
            y: Coordenada Y
            duration: Duração da pressão em ms
        """
        try:
            self.memuc.long_press(self.vm_index, x, y, duration)
            logger.debug(f"Long press em ({x}, {y}) por {duration}ms")

            time.sleep(duration / 1000.0)

        except Exception as e:
            logger.error(f"Erro ao executar long press: {e}")

    # Ações específicas do jogo

    def move_character(self, direction: Optional[Tuple[float, float]] = None):
        """
        Move o personagem usando joystick virtual

        Args:
            direction: Tuple (dx, dy) normalizado, ou None para movimento aleatório
        """
        if direction is None:
            # Movimento aleatório
            angle = random.uniform(0, 2 * np.pi)
            direction = (np.cos(angle), np.sin(angle))

        # Normaliza direção
        magnitude = np.sqrt(direction[0]**2 + direction[1]**2)
        if magnitude > 0:
            direction = (direction[0] / magnitude, direction[1] / magnitude)

        # Calcula posição do joystick
        joystick_radius = 80
        target_x = int(self.joystick_center[0] + direction[0] * joystick_radius)
        target_y = int(self.joystick_center[1] + direction[1] * joystick_radius)

        # Swipe do centro para a direção
        self.swipe(
            self.joystick_center[0],
            self.joystick_center[1],
            target_x,
            target_y,
            duration=200
        )

        logger.debug(f"Movimento na direção {direction}")

    def auto_shoot(self):
        """Atira automaticamente"""
        self.tap(self.shoot_button[0], self.shoot_button[1], duration=50)

    def use_skill(self, skill_index: int):
        """
        Usa habilidade específica

        Args:
            skill_index: Índice da habilidade (0-2)
        """
        if 0 <= skill_index < len(self.skill_buttons):
            skill_pos = self.skill_buttons[skill_index]
            self.tap(skill_pos[0], skill_pos[1], duration=100)
            logger.info(f"Usando skill {skill_index + 1}")

    def dodge_roll(self, direction: Tuple[float, float] = (1, 0)):
        """
        Executa rolamento de esquiva

        Args:
            direction: Direção do rolamento
        """
        # Double tap no joystick na direção
        joystick_radius = 100
        target_x = int(self.joystick_center[0] + direction[0] * joystick_radius)
        target_y = int(self.joystick_center[1] + direction[1] * joystick_radius)

        # Primeiro tap
        self.tap(target_x, target_y, duration=50)
        time.sleep(0.1)

        # Segundo tap rápido
        self.tap(target_x, target_y, duration=50)

        logger.info("Esquiva executada")

    def collect_items(self, screenshot: np.ndarray):
        """
        Detecta e coleta itens no chão

        Args:
            screenshot: Screenshot atual
        """
        # Detecta áreas brilhantes (items geralmente brilham)
        hsv = cv2.cvtColor(screenshot, cv2.COLOR_BGR2HSV)

        # Threshold para objetos brilhantes
        lower_bright = np.array([0, 0, 200])
        upper_bright = np.array([180, 50, 255])

        mask = cv2.inRange(hsv, lower_bright, upper_bright)

        # Encontra contornos
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Move em direção aos itens
        if contours:
            # Pega o item mais próximo do centro
            center_screen = (self.screen_width // 2, self.screen_height // 2)

            closest_item = None
            min_distance = float('inf')

            for contour in contours:
                M = cv2.moments(contour)
                if M["m00"] > 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])

                    distance = np.sqrt((cx - center_screen[0])**2 + (cy - center_screen[1])**2)

                    if distance < min_distance:
                        min_distance = distance
                        closest_item = (cx, cy)

            if closest_item:
                # Move na direção do item
                dx = closest_item[0] - center_screen[0]
                dy = closest_item[1] - center_screen[1]

                # Normaliza
                magnitude = np.sqrt(dx**2 + dy**2)
                if magnitude > 0:
                    direction = (dx / magnitude, dy / magnitude)
                    self.move_character(direction)

                    logger.debug(f"Coletando item em {closest_item}")

    def aim_at_enemy(self, screenshot: np.ndarray) -> bool:
        """
        Detecta inimigos e mira neles

        Args:
            screenshot: Screenshot atual

        Returns:
            True se encontrou inimigo
        """
        # Detecta objetos vermelhos (geralmente inimigos)
        hsv = cv2.cvtColor(screenshot, cv2.COLOR_BGR2HSV)

        # Range para vermelho
        lower_red1 = np.array([0, 100, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([160, 100, 100])
        upper_red2 = np.array([180, 255, 255])

        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = cv2.bitwise_or(mask1, mask2)

        # Encontra contornos
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if contours:
            # Encontra inimigo mais próximo
            center_screen = (self.screen_width // 2, self.screen_height // 2)

            closest_enemy = None
            min_distance = float('inf')

            for contour in contours:
                area = cv2.contourArea(contour)

                # Filtra ruído
                if area < 100:
                    continue

                M = cv2.moments(contour)
                if M["m00"] > 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])

                    distance = np.sqrt((cx - center_screen[0])**2 + (cy - center_screen[1])**2)

                    if distance < min_distance:
                        min_distance = distance
                        closest_enemy = (cx, cy)

            if closest_enemy:
                logger.debug(f"Inimigo detectado em {closest_enemy}")
                return True

        return False

    def emergency_heal(self):
        """Usa item de cura de emergência"""
        # Posição do botão de cura (ajustar conforme o jogo)
        heal_button = (540, 1400)
        self.tap(heal_button[0], heal_button[1])
        logger.info("Usando cura de emergência")

    def back_button(self):
        """Pressiona botão voltar do Android"""
        try:
            self.memuc.trigger_keystroke(self.vm_index, "back")
            logger.debug("Botão voltar pressionado")
            time.sleep(0.3)
        except Exception as e:
            logger.error(f"Erro ao pressionar voltar: {e}")

    def home_button(self):
        """Pressiona botão home do Android"""
        try:
            self.memuc.trigger_keystroke(self.vm_index, "home")
            logger.debug("Botão home pressionado")
            time.sleep(0.3)
        except Exception as e:
            logger.error(f"Erro ao pressionar home: {e}")

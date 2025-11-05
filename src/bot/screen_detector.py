"""
Screen detection system using template matching and image analysis
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Optional, List, Tuple, Dict
from loguru import logger
import pytesseract


class ScreenDetector:
    """
    Detecta em qual tela o jogo está baseado em templates e características visuais

    Usa template matching e OCR para identificar diferentes estados do jogo
    """

    def __init__(self, templates_dir: str = "templates"):
        """
        Inicializa o detector de telas

        Args:
            templates_dir: Diretório com imagens de referência
        """
        self.templates_dir = Path(templates_dir)
        self.templates = {}
        self.confidence_threshold = 0.7
        self._load_templates()

        logger.info(f"ScreenDetector inicializado com {len(self.templates)} templates")

    def _load_templates(self):
        """Carrega templates de imagens de referência"""
        if not self.templates_dir.exists():
            logger.warning(f"Diretório de templates não encontrado: {self.templates_dir}")
            self.templates_dir.mkdir(parents=True, exist_ok=True)
            return

        # Carrega todos os templates disponíveis
        template_files = list(self.templates_dir.glob("*.png"))
        template_files.extend(self.templates_dir.glob("*.jpg"))

        for template_file in template_files:
            screen_name = template_file.stem
            template_img = cv2.imread(str(template_file))

            if template_img is not None:
                self.templates[screen_name] = template_img
                logger.debug(f"Template carregado: {screen_name}")

    def detect_screen(self, screenshot: np.ndarray) -> str:
        """
        Detecta qual tela está sendo exibida

        Args:
            screenshot: Screenshot do emulador

        Returns:
            Nome da tela detectada
        """
        if screenshot is None or screenshot.size == 0:
            return 'unknown'

        # Tenta detectar usando templates
        if self.templates:
            detected = self._match_templates(screenshot)
            if detected:
                return detected

        # Fallback: análise heurística baseada em características
        return self._heuristic_detection(screenshot)

    def _match_templates(self, screenshot: np.ndarray) -> Optional[str]:
        """
        Tenta encontrar match com templates carregados

        Args:
            screenshot: Screenshot para analisar

        Returns:
            Nome da tela se encontrada, None caso contrário
        """
        best_match = None
        best_score = 0

        for screen_name, template in self.templates.items():
            try:
                # Converte para escala de cinza
                screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
                template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)

                # Template matching
                result = cv2.matchTemplate(
                    screenshot_gray,
                    template_gray,
                    cv2.TM_CCOEFF_NORMED
                )

                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

                if max_val > best_score and max_val > self.confidence_threshold:
                    best_score = max_val
                    best_match = screen_name

                    logger.debug(f"Match encontrado: {screen_name} (confiança: {max_val:.2f})")

            except Exception as e:
                logger.error(f"Erro ao comparar template {screen_name}: {e}")
                continue

        return best_match

    def _heuristic_detection(self, screenshot: np.ndarray) -> str:
        """
        Detecção heurística baseada em características da imagem

        Args:
            screenshot: Screenshot para analisar

        Returns:
            Nome da tela detectada
        """
        # Análise de cores dominantes
        avg_color = np.mean(screenshot, axis=(0, 1))

        # Detecta se é tela escura (loading ou gameplay noturno)
        if np.mean(avg_color) < 50:
            if self._is_loading_screen(screenshot):
                return 'loading'

        # Tenta detectar texto específico com OCR
        detected_text = self._extract_text(screenshot)

        if detected_text:
            text_lower = detected_text.lower()

            # Palavras-chave para identificar telas
            if any(word in text_lower for word in ['menu', 'play', 'start']):
                return 'main_menu'
            elif any(word in text_lower for word in ['reward', 'claim', 'collect']):
                return 'reward_screen'
            elif any(word in text_lower for word in ['level up', 'upgrade', 'skill']):
                return 'level_up'
            elif any(word in text_lower for word in ['died', 'death', 'retry', 'revive']):
                return 'death_screen'
            elif any(word in text_lower for word in ['pause', 'resume']):
                return 'pause_menu'
            elif any(word in text_lower for word in ['settings', 'options', 'config']):
                return 'settings'

        # Detecta elementos de UI de gameplay
        if self._has_gameplay_ui(screenshot):
            return 'gameplay'

        return 'unknown'

    def _is_loading_screen(self, screenshot: np.ndarray) -> bool:
        """
        Detecta se é tela de loading

        Args:
            screenshot: Screenshot para analisar

        Returns:
            True se for tela de loading
        """
        # Procura por elementos circulares (loading spinner)
        gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
        circles = cv2.HoughCircles(
            gray,
            cv2.HOUGH_GRADIENT,
            dp=1,
            minDist=50,
            param1=50,
            param2=30,
            minRadius=10,
            maxRadius=50
        )

        return circles is not None

    def _has_gameplay_ui(self, screenshot: np.ndarray) -> bool:
        """
        Detecta elementos de UI de gameplay (joystick, botões de ação)

        Args:
            screenshot: Screenshot para analisar

        Returns:
            True se tiver elementos de gameplay
        """
        # Procura por círculos (joystick) nos cantos inferiores
        height, width = screenshot.shape[:2]

        # Região inferior esquerda (joystick de movimento)
        left_region = screenshot[int(height * 0.6):, :int(width * 0.3)]

        # Região inferior direita (botões de ação)
        right_region = screenshot[int(height * 0.6):, int(width * 0.7):]

        # Detecta círculos em ambas regiões
        has_left_ui = self._detect_circles_in_region(left_region)
        has_right_ui = self._detect_circles_in_region(right_region)

        return has_left_ui or has_right_ui

    def _detect_circles_in_region(self, region: np.ndarray) -> bool:
        """
        Detecta círculos em uma região da imagem

        Args:
            region: Região da imagem para analisar

        Returns:
            True se encontrar círculos
        """
        try:
            gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
            circles = cv2.HoughCircles(
                gray,
                cv2.HOUGH_GRADIENT,
                dp=1,
                minDist=30,
                param1=50,
                param2=25,
                minRadius=20,
                maxRadius=80
            )
            return circles is not None
        except:
            return False

    def _extract_text(self, screenshot: np.ndarray) -> str:
        """
        Extrai texto da imagem usando OCR

        Args:
            screenshot: Screenshot para analisar

        Returns:
            Texto extraído
        """
        try:
            # Pré-processamento para melhorar OCR
            gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)

            # Aumenta contraste
            gray = cv2.equalizeHist(gray)

            # Threshold adaptativo
            thresh = cv2.adaptiveThreshold(
                gray, 255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                11, 2
            )

            # OCR
            text = pytesseract.image_to_string(thresh)
            return text.strip()

        except Exception as e:
            logger.debug(f"Erro ao extrair texto: {e}")
            return ""

    def add_template(self, screen_name: str, template_img: np.ndarray):
        """
        Adiciona um novo template manualmente

        Args:
            screen_name: Nome da tela
            template_img: Imagem do template
        """
        self.templates[screen_name] = template_img
        logger.info(f"Template adicionado: {screen_name}")

    def save_template(self, screen_name: str, screenshot: np.ndarray):
        """
        Salva screenshot como template para detecção futura

        Args:
            screen_name: Nome da tela
            screenshot: Screenshot para salvar
        """
        template_path = self.templates_dir / f"{screen_name}.png"
        cv2.imwrite(str(template_path), screenshot)
        self.templates[screen_name] = screenshot
        logger.info(f"Template salvo: {template_path}")

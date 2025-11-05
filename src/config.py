"""
Configuration settings for Last Z Bot
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configurações globais do bot"""

    # Diretórios
    BASE_DIR = Path(__file__).parent.parent
    TEMPLATES_DIR = BASE_DIR / "templates"
    LOGS_DIR = BASE_DIR / "logs"
    CONFIG_DIR = BASE_DIR / "config"

    # MEmu settings
    MEMUC_PATH = os.getenv("MEMUC_PATH", None)  # Caminho para memuc.exe
    VM_INDEX = int(os.getenv("VM_INDEX", 0))  # Índice da VM

    # Resolução do emulador
    SCREEN_WIDTH = int(os.getenv("SCREEN_WIDTH", 1080))
    SCREEN_HEIGHT = int(os.getenv("SCREEN_HEIGHT", 1920))

    # Bot behavior settings
    ACTION_DELAY = float(os.getenv("ACTION_DELAY", 0.5))  # Delay entre ações (segundos)
    SCREENSHOT_INTERVAL = float(os.getenv("SCREENSHOT_INTERVAL", 0.3))  # Intervalo entre screenshots

    # Template matching
    TEMPLATE_CONFIDENCE = float(os.getenv("TEMPLATE_CONFIDENCE", 0.7))  # Threshold de confiança

    # Gameplay settings
    AUTO_COLLECT_ITEMS = os.getenv("AUTO_COLLECT_ITEMS", "true").lower() == "true"
    AUTO_USE_SKILLS = os.getenv("AUTO_USE_SKILLS", "true").lower() == "true"
    SKILL_COOLDOWN = float(os.getenv("SKILL_COOLDOWN", 5.0))  # Cooldown entre skills (segundos)

    # Movement strategy
    MOVEMENT_STRATEGY = os.getenv("MOVEMENT_STRATEGY", "aggressive")  # aggressive, defensive, balanced
    DODGE_ENABLED = os.getenv("DODGE_ENABLED", "true").lower() == "true"

    # Safety settings
    MAX_CONSECUTIVE_ERRORS = int(os.getenv("MAX_CONSECUTIVE_ERRORS", 5))
    RESTART_ON_DEATH = os.getenv("RESTART_ON_DEATH", "true").lower() == "true"

    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_TO_FILE = os.getenv("LOG_TO_FILE", "true").lower() == "true"
    LOG_FILE = LOGS_DIR / "lastz_bot.log"

    # Controls coordinates (adjust based on your game layout)
    JOYSTICK_CENTER = (200, 1600)
    SHOOT_BUTTON = (880, 1600)
    SKILL_BUTTONS = [
        (880, 1400),  # Skill 1
        (880, 1250),  # Skill 2
        (880, 1100),  # Skill 3
    ]

    # Button coordinates for different screens
    PLAY_BUTTON = (540, 960)
    CLAIM_REWARD_BUTTON = (540, 1200)
    RETRY_BUTTON = (540, 1100)
    RESUME_BUTTON = (540, 800)
    BACK_BUTTON = (100, 100)

    @classmethod
    def ensure_directories(cls):
        """Cria diretórios necessários se não existirem"""
        cls.TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
        cls.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        cls.CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_coords(cls, name: str):
        """
        Retorna coordenadas para um elemento específico

        Args:
            name: Nome do elemento

        Returns:
            Tuple com coordenadas (x, y)
        """
        coords_map = {
            'joystick': cls.JOYSTICK_CENTER,
            'shoot': cls.SHOOT_BUTTON,
            'skill1': cls.SKILL_BUTTONS[0] if len(cls.SKILL_BUTTONS) > 0 else None,
            'skill2': cls.SKILL_BUTTONS[1] if len(cls.SKILL_BUTTONS) > 1 else None,
            'skill3': cls.SKILL_BUTTONS[2] if len(cls.SKILL_BUTTONS) > 2 else None,
            'play': cls.PLAY_BUTTON,
            'claim': cls.CLAIM_REWARD_BUTTON,
            'retry': cls.RETRY_BUTTON,
            'resume': cls.RESUME_BUTTON,
            'back': cls.BACK_BUTTON,
        }

        return coords_map.get(name)


# Inicializa diretórios
Config.ensure_directories()

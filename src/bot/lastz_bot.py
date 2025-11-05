"""
Main Bot class for Last Z: Survival Shooter automation
"""

import time
from typing import Optional, Dict, Any
from loguru import logger
from pymemuc import PyMemuc

from .screen_detector import ScreenDetector
from .action_handler import ActionHandler


class LastZBot:
    """
    Bot principal para automatizar Last Z: Survival Shooter no MEmu

    Attributes:
        vm_index: Índice da VM do MEmu
        memuc: Instância do PyMemuc
        screen_detector: Detector de telas
        action_handler: Gerenciador de ações
        running: Estado de execução do bot
        current_screen: Tela atual detectada
    """

    def __init__(self, vm_index: int = 0, memuc_path: Optional[str] = None):
        """
        Inicializa o bot

        Args:
            vm_index: Índice da VM do MEmu (padrão: 0)
            memuc_path: Caminho para o MEmu (opcional)
        """
        self.vm_index = vm_index
        self.memuc = PyMemuc(memuc_path=memuc_path)
        self.screen_detector = ScreenDetector()
        self.action_handler = ActionHandler(self.memuc, self.vm_index)
        self.running = False
        self.current_screen = None
        self.state_history = []

        logger.info(f"LastZBot inicializado para VM {vm_index}")

    def start(self):
        """Inicia o bot"""
        logger.info("Iniciando bot...")

        # Verifica se a VM está rodando
        if not self._check_vm_running():
            logger.info(f"Iniciando VM {self.vm_index}...")
            self.memuc.start_vm(self.vm_index)
            time.sleep(10)  # Aguarda VM iniciar

        self.running = True
        self._main_loop()

    def stop(self):
        """Para o bot"""
        logger.info("Parando bot...")
        self.running = False

    def _check_vm_running(self) -> bool:
        """Verifica se a VM está rodando"""
        try:
            vm_list = self.memuc.list_vm_info()
            for vm in vm_list:
                if vm.get('index') == self.vm_index:
                    return vm.get('running', False)
            return False
        except Exception as e:
            logger.error(f"Erro ao verificar VM: {e}")
            return False

    def _main_loop(self):
        """Loop principal do bot"""
        logger.info("Entrando no loop principal...")

        while self.running:
            try:
                # Captura screenshot
                screenshot = self.action_handler.take_screenshot()

                if screenshot is None:
                    logger.warning("Falha ao capturar screenshot")
                    time.sleep(2)
                    continue

                # Detecta a tela atual
                detected_screen = self.screen_detector.detect_screen(screenshot)

                if detected_screen != self.current_screen:
                    logger.info(f"Tela mudou: {self.current_screen} -> {detected_screen}")
                    self.current_screen = detected_screen
                    self.state_history.append({
                        'screen': detected_screen,
                        'timestamp': time.time()
                    })

                # Executa ação baseada na tela atual
                self._execute_action_for_screen(detected_screen, screenshot)

                # Pequeno delay entre ações
                time.sleep(0.5)

            except KeyboardInterrupt:
                logger.info("Interrupção do usuário")
                self.stop()
                break
            except Exception as e:
                logger.error(f"Erro no loop principal: {e}")
                time.sleep(2)

    def _execute_action_for_screen(self, screen: str, screenshot):
        """
        Executa ação apropriada baseada na tela detectada

        Args:
            screen: Nome da tela detectada
            screenshot: Screenshot atual
        """
        logger.debug(f"Executando ação para tela: {screen}")

        # Roteador de ações baseado na tela
        actions_map = {
            'main_menu': self._handle_main_menu,
            'gameplay': self._handle_gameplay,
            'loading': self._handle_loading,
            'reward_screen': self._handle_reward_screen,
            'level_up': self._handle_level_up,
            'death_screen': self._handle_death_screen,
            'pause_menu': self._handle_pause_menu,
            'settings': self._handle_settings,
            'unknown': self._handle_unknown
        }

        handler = actions_map.get(screen, self._handle_unknown)
        handler(screenshot)

    # Handlers para cada tipo de tela

    def _handle_main_menu(self, screenshot):
        """Ações no menu principal"""
        logger.info("No menu principal - iniciando jogo")
        # Clica no botão de jogar (coordenadas aproximadas)
        self.action_handler.tap(540, 960)  # Centro inferior
        time.sleep(1)

    def _handle_gameplay(self, screenshot):
        """Ações durante o gameplay"""
        logger.debug("Em gameplay - executando estratégia")

        # Aqui você pode implementar a lógica do jogo:
        # - Detectar inimigos
        # - Movimentar personagem
        # - Atirar
        # - Coletar itens

        # Exemplo básico: movimento e tiro
        self.action_handler.move_character()
        self.action_handler.auto_shoot()

    def _handle_loading(self, screenshot):
        """Aguarda durante loading"""
        logger.debug("Em tela de carregamento - aguardando...")
        time.sleep(1)

    def _handle_reward_screen(self, screenshot):
        """Coleta recompensas"""
        logger.info("Tela de recompensa - coletando")
        self.action_handler.tap(540, 1200)  # Botão de coletar
        time.sleep(0.5)

    def _handle_level_up(self, screenshot):
        """Escolhe upgrade de level up"""
        logger.info("Level up - selecionando upgrade")
        # Clica no upgrade do meio (exemplo)
        self.action_handler.tap(540, 800)
        time.sleep(0.5)

    def _handle_death_screen(self, screenshot):
        """Ações na tela de morte"""
        logger.info("Morte detectada - reiniciando")
        # Clica em reviver ou voltar ao menu
        self.action_handler.tap(540, 1100)
        time.sleep(2)

    def _handle_pause_menu(self, screenshot):
        """Ações no menu de pausa"""
        logger.info("Menu de pausa - retomando jogo")
        self.action_handler.tap(540, 800)  # Resume
        time.sleep(0.5)

    def _handle_settings(self, screenshot):
        """Ações nas configurações"""
        logger.info("Nas configurações - voltando")
        self.action_handler.tap(100, 100)  # Botão voltar
        time.sleep(0.5)

    def _handle_unknown(self, screenshot):
        """Ações quando tela é desconhecida"""
        logger.warning("Tela desconhecida - tentando clicar no centro")
        self.action_handler.tap(540, 960)
        time.sleep(1)

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do bot"""
        return {
            'running': self.running,
            'current_screen': self.current_screen,
            'vm_index': self.vm_index,
            'state_history_length': len(self.state_history)
        }

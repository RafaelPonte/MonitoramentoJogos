"""
Main entry point for Last Z Bot

Usage:
    python main.py [options]

Options:
    --vm-index INDEX    MEmu VM index (default: 0)
    --debug             Enable debug logging
    --save-screenshots  Save screenshots for debugging
"""

import sys
import argparse
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from loguru import logger
from src.bot.lastz_bot import LastZBot
from src.config import Config


def setup_logging(debug: bool = False):
    """
    Configura sistema de logging

    Args:
        debug: Se True, ativa modo debug
    """
    # Remove handler padrão
    logger.remove()

    # Nível de log
    log_level = "DEBUG" if debug else Config.LOG_LEVEL

    # Console output com cores
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=log_level,
        colorize=True
    )

    # File output se habilitado
    if Config.LOG_TO_FILE:
        logger.add(
            Config.LOG_FILE,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}",
            level=log_level,
            rotation="10 MB",
            retention="7 days",
            compression="zip"
        )

    logger.info(f"Logging configurado - Nível: {log_level}")


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Last Z: Survival Shooter Bot for MEmu Emulator",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        "--vm-index",
        type=int,
        default=Config.VM_INDEX,
        help=f"MEmu VM index (default: {Config.VM_INDEX})"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )

    parser.add_argument(
        "--save-screenshots",
        action="store_true",
        help="Save screenshots for debugging"
    )

    parser.add_argument(
        "--memuc-path",
        type=str,
        default=Config.MEMUC_PATH,
        help="Path to memuc.exe"
    )

    return parser.parse_args()


def print_banner():
    """Print welcome banner"""
    banner = """
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║         Last Z: Survival Shooter Bot v1.0            ║
    ║                                                       ║
    ║              Automated Gameplay Bot                   ║
    ║              for MEmu Emulator                        ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
    """
    print(banner)


def print_config_info(args):
    """Print configuration information"""
    print("\n📋 Configuração:")
    print(f"  • VM Index: {args.vm_index}")
    print(f"  • MEmu Path: {args.memuc_path or 'Auto-detect'}")
    print(f"  • Debug Mode: {'Enabled' if args.debug else 'Disabled'}")
    print(f"  • Save Screenshots: {'Enabled' if args.save_screenshots else 'Disabled'}")
    print(f"  • Movement Strategy: {Config.MOVEMENT_STRATEGY}")
    print(f"  • Auto Collect Items: {Config.AUTO_COLLECT_ITEMS}")
    print(f"  • Auto Use Skills: {Config.AUTO_USE_SKILLS}")
    print()


def main():
    """Main function"""
    # Parse arguments
    args = parse_arguments()

    # Setup logging
    setup_logging(debug=args.debug)

    # Print banner
    print_banner()

    # Print config
    print_config_info(args)

    logger.info("Iniciando Last Z Bot...")

    try:
        # Cria instância do bot
        bot = LastZBot(
            vm_index=args.vm_index,
            memuc_path=args.memuc_path
        )

        # Mensagem de início
        print("🤖 Bot pronto! Pressione Ctrl+C para parar.\n")

        # Inicia bot
        bot.start()

    except KeyboardInterrupt:
        print("\n\n⏹️  Bot interrompido pelo usuário")
        logger.info("Bot parado pelo usuário")

    except Exception as e:
        logger.exception(f"Erro fatal: {e}")
        print(f"\n❌ Erro fatal: {e}")
        return 1

    finally:
        print("\n👋 Até logo!")

    return 0


if __name__ == "__main__":
    sys.exit(main())

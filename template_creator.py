"""
Utility script to create templates for screen detection

Usage:
    python template_creator.py --screen-name main_menu
"""

import sys
import argparse
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from loguru import logger
from pymemuc import PyMemuc
import cv2
from src.config import Config


def capture_and_save_template(
    vm_index: int,
    screen_name: str,
    memuc_path: str = None,
    region: tuple = None
):
    """
    Captura screenshot e salva como template

    Args:
        vm_index: Índice da VM
        screen_name: Nome da tela/template
        memuc_path: Caminho para memuc
        region: Região para recortar (x, y, width, height)
    """
    logger.info(f"Criando template '{screen_name}'...")

    # Inicializa MEmu
    memuc = PyMemuc(memuc_path=memuc_path)

    try:
        # Captura screenshot
        screenshot_path = f"temp_screenshot_{vm_index}.png"
        memuc.trigger_keystroke(vm_index, "screenshot")

        time.sleep(1)  # Aguarda salvamento

        # Lê imagem
        img = cv2.imread(screenshot_path)

        if img is None:
            logger.error("Falha ao capturar screenshot")
            return False

        # Recorta região se especificado
        if region:
            x, y, w, h = region
            img = img[y:y+h, x:x+w]

        # Salva template
        template_path = Config.TEMPLATES_DIR / f"{screen_name}.png"
        cv2.imwrite(str(template_path), img)

        logger.info(f"Template salvo: {template_path}")

        # Mostra preview
        cv2.imshow(f"Template: {screen_name}", img)
        logger.info("Pressione qualquer tecla para fechar...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        # Remove arquivo temporário
        import os
        try:
            os.remove(screenshot_path)
        except:
            pass

        return True

    except Exception as e:
        logger.error(f"Erro ao criar template: {e}")
        return False


def interactive_mode(vm_index: int, memuc_path: str = None):
    """
    Modo interativo para criar múltiplos templates

    Args:
        vm_index: Índice da VM
        memuc_path: Caminho para memuc
    """
    print("\n" + "="*60)
    print("     Modo Interativo - Criação de Templates")
    print("="*60)
    print("\nInstruções:")
    print("1. Navegue até a tela desejada no jogo")
    print("2. Digite o nome da tela")
    print("3. Pressione Enter para capturar")
    print("4. Digite 'quit' para sair\n")

    while True:
        screen_name = input("\nNome da tela (ou 'quit' para sair): ").strip()

        if screen_name.lower() in ['quit', 'exit', 'q']:
            break

        if not screen_name:
            print("❌ Nome inválido!")
            continue

        print(f"\n📸 Capturando template '{screen_name}' em 3 segundos...")
        print("   Certifique-se de que a tela correta está visível!")

        for i in range(3, 0, -1):
            print(f"   {i}...")
            time.sleep(1)

        if capture_and_save_template(vm_index, screen_name, memuc_path):
            print(f"✅ Template '{screen_name}' criado com sucesso!")
        else:
            print(f"❌ Falha ao criar template '{screen_name}'")

    print("\n👋 Até logo!")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Create templates for screen detection"
    )

    parser.add_argument(
        "--vm-index",
        type=int,
        default=0,
        help="MEmu VM index"
    )

    parser.add_argument(
        "--screen-name",
        type=str,
        help="Name of the screen/template"
    )

    parser.add_argument(
        "--memuc-path",
        type=str,
        default=Config.MEMUC_PATH,
        help="Path to memuc.exe"
    )

    parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Interactive mode to create multiple templates"
    )

    parser.add_argument(
        "--region",
        type=str,
        help="Region to crop (format: x,y,width,height)"
    )

    args = parser.parse_args()

    # Parse region if provided
    region = None
    if args.region:
        try:
            region = tuple(map(int, args.region.split(',')))
            if len(region) != 4:
                raise ValueError
        except:
            print("❌ Formato de região inválido. Use: x,y,width,height")
            return 1

    # Ensure templates directory exists
    Config.TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

    if args.interactive:
        # Interactive mode
        interactive_mode(args.vm_index, args.memuc_path)
    elif args.screen_name:
        # Single template mode
        print(f"\n📸 Capturando template '{args.screen_name}' em 3 segundos...")
        print("   Certifique-se de que a tela correta está visível!")

        for i in range(3, 0, -1):
            print(f"   {i}...")
            time.sleep(1)

        if capture_and_save_template(
            args.vm_index,
            args.screen_name,
            args.memuc_path,
            region
        ):
            print(f"✅ Template criado com sucesso!")
            return 0
        else:
            print(f"❌ Falha ao criar template")
            return 1
    else:
        parser.print_help()
        print("\n💡 Dica: Use --interactive para modo interativo")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

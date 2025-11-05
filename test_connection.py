"""
Test script to verify MEmu connection

Usage:
    python test_connection.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from loguru import logger
from pymemuc import PyMemuc
from src.config import Config
import cv2
import time


def test_memuc_connection():
    """Test basic MEmu connection"""
    print("\n" + "="*60)
    print("     Teste de Conexão MEmu")
    print("="*60 + "\n")

    try:
        # Initialize PyMemuc
        print(f"📂 MEmu Path: {Config.MEMUC_PATH or 'Auto-detect'}")
        memuc = PyMemuc(memuc_path=Config.MEMUC_PATH)
        print("✅ PyMemuc inicializado\n")

        # List VMs
        print("📋 Listando VMs...")
        vm_list = memuc.list_vm_info()

        if not vm_list:
            print("❌ Nenhuma VM encontrada!")
            return False

        print(f"✅ {len(vm_list)} VM(s) encontrada(s):\n")

        for vm in vm_list:
            index = vm.get('index', 'N/A')
            title = vm.get('title', 'N/A')
            running = "🟢 Rodando" if vm.get('running', False) else "🔴 Parada"

            print(f"  • VM {index}: {title} - {running}")

        # Test target VM
        print(f"\n🎯 Testando VM {Config.VM_INDEX}...")

        # Check if running
        target_vm = next((vm for vm in vm_list if vm.get('index') == Config.VM_INDEX), None)

        if not target_vm:
            print(f"❌ VM {Config.VM_INDEX} não encontrada!")
            return False

        is_running = target_vm.get('running', False)

        if not is_running:
            print(f"⚠️  VM {Config.VM_INDEX} não está rodando")
            response = input("Deseja iniciar a VM? (s/n): ").strip().lower()

            if response == 's':
                print(f"🚀 Iniciando VM {Config.VM_INDEX}...")
                memuc.start_vm(Config.VM_INDEX)
                print("⏳ Aguardando VM iniciar (15 segundos)...")
                time.sleep(15)
                print("✅ VM iniciada")
            else:
                print("❌ Teste cancelado")
                return False

        # Test screenshot
        print(f"\n📸 Testando captura de screenshot...")

        screenshot_path = f"test_screenshot.png"
        memuc.trigger_keystroke(Config.VM_INDEX, "screenshot")

        time.sleep(1)

        # Try to read screenshot
        img = cv2.imread(screenshot_path)

        if img is not None:
            height, width = img.shape[:2]
            print(f"✅ Screenshot capturado com sucesso!")
            print(f"   Resolução: {width}x{height}")

            # Check resolution
            if width != Config.SCREEN_WIDTH or height != Config.SCREEN_HEIGHT:
                print(f"⚠️  Aviso: Resolução diferente da configurada!")
                print(f"   Configurado: {Config.SCREEN_WIDTH}x{Config.SCREEN_HEIGHT}")
                print(f"   Real: {width}x{height}")
                print(f"   Atualize SCREEN_WIDTH e SCREEN_HEIGHT no .env")

            # Show preview
            print("\n👁️  Mostrando preview do screenshot...")
            cv2.imshow("Test Screenshot", img)
            print("   Pressione qualquer tecla para fechar...")
            cv2.waitKey(0)
            cv2.destroyAllWindows()

            # Clean up
            import os
            try:
                os.remove(screenshot_path)
            except:
                pass

        else:
            print("❌ Falha ao capturar screenshot!")
            return False

        # Test tap
        print("\n👆 Testando tap...")
        print("   Um tap será executado no centro da tela em 3 segundos...")

        for i in range(3, 0, -1):
            print(f"   {i}...")
            time.sleep(1)

        center_x = Config.SCREEN_WIDTH // 2
        center_y = Config.SCREEN_HEIGHT // 2

        memuc.tap(Config.VM_INDEX, center_x, center_y)
        print(f"✅ Tap executado em ({center_x}, {center_y})")

        print("\n" + "="*60)
        print("     ✅ Todos os testes passaram!")
        print("="*60 + "\n")

        print("💡 Próximos passos:")
        print("   1. Ajuste as coordenadas em src/config.py se necessário")
        print("   2. Crie templates com: python template_creator.py -i")
        print("   3. Execute o bot com: python main.py\n")

        return True

    except Exception as e:
        print(f"\n❌ Erro durante teste: {e}")
        logger.exception(e)
        return False


def main():
    """Main function"""
    success = test_memuc_connection()
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())

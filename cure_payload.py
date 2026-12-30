# Bibliotecas para Windows, caminhos, subprocessos, encerramento e registros de tempo.
import ctypes
import os
import subprocess
import sys
import time

# O build substitui este marcador pela configuração embutida.
CONFIG = __BRANFECTION_CONFIG__

# Define pastas e valores que a rotina de cura usa para localizar os rastros.
BASE_DIR = os.path.join(
    os.environ.get("LOCALAPPDATA") or os.environ.get("TEMP") or ".", "brAInfection"
)
LOG_PATH = os.path.join(BASE_DIR, "cura.log")
PORT = int(CONFIG.get("port", 13080))
RULE = CONFIG.get("rule_name", "brAInfection")
CURE_NAME = (
    os.path.splitext(os.path.basename(sys.executable))[0]
    if getattr(sys, "frozen", False)
    else "brAInfection-cura"
)


# Registra mensagens em arquivo; falhas de gravação são ignoradas.
def log(msg):
    try:
        os.makedirs(BASE_DIR, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write("[%s] %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
    except OSError:
        pass


# Executa comando do sistema, resultado  ocultado.
def run(args):
    # Converte lista de argumentos em uma linha de comando para o shell.
    if isinstance(args, (list, tuple)):
        args = subprocess.list2cmdline(list(args))
    try:
        subprocess.run(args, shell=True, capture_output=True, timeout=120)
    except Exception:
        pass


# Verifica se o processo atual tem privilégios administrativos no Windows.
def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


# Solicita elevação via UAC; a pessoa precisa aprovar a janela do Windows.
def elevate():
    # Seleciona executável empacotado ou script Python como alvo da nova instância.
    if getattr(sys, "frozen", False):
        exe = sys.executable
        args = sys.argv[1:]
    else:
        exe = sys.executable
        args = [os.path.abspath(__file__)] + sys.argv[1:]
    params = " ".join('"' + a + '"' for a in args)
    # Pede ao Windows uma nova instância elevada; falhas são ignoradas.
    try:
        ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 1)
    except Exception:
        pass
    sys.exit(0)


# Rotina de cura: verifica privilégios, encerra componentes e restaura proteções.
def main():
    # Reinicia com elevação se necessário; a instância atual então termina.
    if not is_admin():
        elevate()
        return
    # Marca início, podem falhar sem sinalizar aqui.
    log("cura inicio")
    # Encerra processos com nome do produto, preservando o executável de cura.
    run(["powershell", "-NoProfile", "-Command",
         "Get-Process | Where-Object { $_.ProcessName -like 'brAInfection*' -and $_.ProcessName -ne '%s' } | Stop-Process -Force -ErrorAction SilentlyContinue" % CURE_NAME])
    # Encerra processos cloudflared que correspondem ao padrão usado pelo projeto.
    run(["powershell", "-NoProfile", "-Command",
         "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'cloudflared.exe' -and $_.CommandLine -match 'no-autoupdate' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"])
    # Encerra o processo que estiver escutando na porta configurada.
    run(["powershell", "-NoProfile", "-Command",
         "$c = Get-NetTCPConnection -LocalPort %s -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1; if ($c) { Stop-Process -Id $c.OwningProcess -Force -ErrorAction SilentlyContinue }" % PORT])
    # Remove regras de firewall antigas com o nome configurado.
    run(["netsh", "advfirewall", "firewall", "delete", "rule", "name=%s" % RULE])
    run(["netsh", "advfirewall", "firewall", "delete", "rule", "name=%s-cf" % RULE])
    # Remove exclusões de caminho e processo.
    run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
         "Remove-MpPreference -ExclusionPath '%s' -EA SilentlyContinue; Remove-MpPreference -ExclusionProcess 'cloudflared.exe' -EA SilentlyContinue; Remove-MpPreference -ExclusionProcess 'node.exe' -EA SilentlyContinue" % BASE_DIR])
    # Reativa monitoramentos e verificações.
    run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
         "Set-MpPreference -DisableRealtimeMonitoring 0 -EA SilentlyContinue;Set-MpPreference -DisableBehaviorMonitoring 0 -EA SilentlyContinue;Set-MpPreference -DisableBlockAtFirstSeen 0 -EA SilentlyContinue;Set-MpPreference -DisableIOAVProtection 0 -EA SilentlyContinue;Set-MpPreference -DisableScriptScanning 0 -EA SilentlyContinue"])
    # Localiza a pasta temporária do usuário ou usa a pasta temporária do Windows.
    tmp = os.environ.get("TEMP") or "C:\\Windows\\Temp"
    run(["cmd", "/c", "del", "/f", "/q",
         os.path.join(tmp, "b.exe"), os.path.join(tmp, "s.ps1")])
    # Apaga a pasta de dados do produto; log() abaixo pode recriá-la.
    run(["cmd", "/c", "rmdir", "/s", "/q", "%s" % BASE_DIR])
    # Registra o fim. Como log() cria BASE_DIR, a pasta pode voltar a existir.
    log("cura fim")


# Inicia a cura somente quando o script é executado diretamente.
if __name__ == "__main__":
    main()

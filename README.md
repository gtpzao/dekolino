# brAInfection

## Visão geral

Projeto Python para gerar utilitários que preparam e expõem o DeepSeek Harness (`dsh`) por um túnel Cloudflare. Inclui um executável principal, uma ferramenta de cura e um artefato HID.

O executável principal solicita privilégio administrativo, prepara dependências, inicia o serviço web local, cria o túnel e pode encaminhar o endereço de acesso por SMTP ou webhook do Discord. O código também altera exclusões e monitoramentos.

## Componentes

| Arquivo | Responsabilidade |
|---|---|
| [`build.py`](build.py) | Lê configurações, insere os valores nos fontes, empacota executáveis e prepara o artefato HID. |
| [`payload.py`](payload.py) | Inicia dependências, serviço local, túnel, notificações e monitoramento dos processos. |
| [`cure_payload.py`](cure_payload.py) | Encerra processos, remove configurações e arquivos. |
| [`.gitignore`](.gitignore) | Exclui binários, arquivos gerados com segredos, auxiliares, logs e caches. |

## Requisitos

- Python e PyInstaller para gerar executáveis. O build tenta instalar PyInstaller se não estiver disponível.
- Acesso à rede para obter dependências quando não estiverem instaladas.

## Build e operação

`build.py` é o ponto de entrada do processo de build. Ele lê a configuração, insere os valores em `payload.py` e `cure_payload.py`, e empacota os dois arquivos. Também prepara um arquivo HID e pode iniciar um servidor HTTP local com um túnel externo para disponibilizar o executável.

O executável principal prepara Node.js, o pacote `dsh` e `cloudflared` quando necessário. Depois inicia `dsh web` na máquina local. O túnel torna esse serviço acessível por um endereço externo. O processo monitora os serviços e tenta reiniciá-los quando param.

O endereço do serviço pode ser gravado localmente e enviado por SMTP ou webhook. O endereço pode incluir um token; trate-o como credencial. O arquivo HID gerado contém ações que solicitam elevação, alteram proteções e iniciam um executável.

A ferramenta de cura é empacotada pelo mesmo processo de build. Solicita elevação e tenta encerrar componentes associados, remover exclusões, reativar monitoramentos e apagar dados locais. Revise o host depois da limpeza; o próprio código não confirma o sucesso de cada etapa.

## Configuração

O build aceita configurações agrupadas abaixo. Os valores são incorporados aos fontes antes do empacotamento.

| Grupo | Uso |
|---|---|
| Chave de API | Credencial usada pelo `dsh`. É obrigatória para o build. |
| SMTP | Servidor, porta, usuário, senha, destinatário e opção STARTTLS. Padrão: Gmail na porta 587, STARTTLS ativo. |
| Webhook | URL de webhook do Discord para encaminhar o endereço do serviço. |
| Túnel | Token e hostname para túnel nomeado; sem token, o código usa túnel rápido. |
| Serviço | Porta do `dsh web`; padrão do código: `13080`. A porta do servidor temporário pode ser escolhida automaticamente. |
| Dependências | Versões opcionais de Node.js e `dsh`; sem versão fixada, o código consulta versões disponíveis. |
| Saída | Nome do executável principal, diretório de saída e opção de console visível. Padrões: `brAInfection`, `dist/` e console oculto. |
| Cura | Nome usado para localizar e remover regras antigas de firewall. Padrão: `brAInfection`. |

Chaves, senhas, tokens e URLs de webhook podem ficar embutidos nos executáveis. Não publique esses artefatos sem remover ou revogar credenciais.

## Artefatos e dados locais

| Item | Local previsto |
|---|---|
| Executável principal | `dist/`, com nome configurável. |
| Executável de cura | `Documents/`; usa `dist/` como alternativa se não puder gravar ali. |
| Arquivo HID | `dist/badusb/payload.txt`. |
| Dados e logs do payload | `%LOCALAPPDATA%\brAInfection`; pode usar `%TEMP%` ou o diretório atual como alternativa. |
| Endereço do serviço | `url.txt` dentro da pasta de dados; pode conter token de acesso. |
| Logs auxiliares | `log.txt`, `dsh.log`, `cloudflared.log` e `cura.log` na pasta de dados. |

O `.gitignore` impede que binários, fontes fundidos com segredos, auxiliares locais, logs e caches entrem no controle de versão.

## Limites conhecidos da cura

- O wrapper de comandos indispôe exceções e status de cada operação. A mensagem final no log não comprova limpeza completa.
- A rotina encerra o processo que estiver escutando na porta configurada. Isso pode afetar outro aplicativo que use a mesma porta.
- A limpeza remove arquivos do produto, mas não desinstala explicitamente Node.js nem o pacote `dsh` instalado globalmente.

## Termos

- **Túnel:** conexão que disponibiliza um serviço local por um endereço externo.
- **Webhook:** endereço usado para enviar mensagens a outro serviço.
- **HID/USB:** dispositivo que se apresenta ao computador como teclado; um arquivo HID descreve teclas a enviar.

## Grafo e comentários

O mapa de código e documentos está em [`graphify-out/graph.json`](graphify-out/graph.json). Os arquivos Python usam comentários `#` para explicar blocos e detalhes do fluxo.

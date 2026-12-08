# Segurança, Windows Defender e Reputação (SmartScreen) — EasyR

Este guia explica **exatamente** por que o Windows alerta sobre executáveis independentes e o passo a passo oficial para que o **EasyR** seja aceito com segurança pelos usuários.

---

## 1. O que já foi resolvido tecnicamente no EasyR

Os falsos positivos de antivírus (Windows Defender / Avast / Kaspersky) em apps Python acontecem quase sempre por 3 motivos — todos já corrigidos no nosso build:

1. **`--onedir` em vez de `--onefile`** ([`build_easyr.spec`](../build_easyr.spec)): executáveis `--onefile` extraem DLLs em `%TEMP%` a cada clique, comportamento parecido com *droppers* de malware. O modo `--onedir` + instalador **Inno Setup 6** extrai os arquivos uma única vez na pasta do programa.
2. **`upx=False`**: compactação UPX é usada por muitos malwares e dispara alertas heurísticos imediatos. Está desativada.
3. **Metadados Windows (`version_info.txt`) + Instalação sem Admin (`PrivilegesRequired=lowest`)**: o executável declara nome, versão, autor e licença GPL-3.0, e o instalador instala em `%LOCALAPPDATA%\Programs\EasyR` sem exigir senha de Administrador (ideal para computadores de universidade).
4. **Arquivo `SHA256SUMS.txt`**: gerado automaticamente pelo [`build_instalador.bat`](../build_instalador.bat) para publicação no GitHub Releases e no seu site, permitindo que qualquer usuário verifique a integridade do instalador.

---

## 2. Por que ainda aparece a tela azul do SmartScreen (e como eliminar)

O **Microsoft Defender SmartScreen** (*"O Windows protegeu o computador"*) **não é um antivírus**: ele é um sistema de **reputação por assinatura digital**. Qualquer `.exe` novo sem certificado digital — mesmo um programa de 5 linhas — recebe esse aviso até ganhar reputação ou ser assinado.

Você tem **3 caminhos reais e oficiais** (do gratuito ao profissional):

### Caminho A — Gratuito e imediato após cada versão: Envio Oficial à Microsoft (WDSI)
Assim que gerar `dist_installer\EasyR_Setup_v1.1.0.exe`:
1. Acesse: **https://www.microsoft.com/en-us/wdsi/filesubmission**
2. Escolha **"Software developer"** (Desenvolvedor de software).
3. Envie o arquivo `EasyR_Setup_v1.1.0.exe` selecionando **"Incorrectly detected / SmartScreen false positive"**.
4. Informe o link do repositório público (`https://github.com/NeivaldoJr/EasyR`).
5. A Microsoft analisa o binário (geralmente em **24 a 72 horas**) e libera aquele hash específico no Windows Defender e no SmartScreen.
6. *Opcional (transparência máxima):* suba o instalador também no **VirusTotal** (`virustotal.com`) e coloque o link do relatório + o hash de `SHA256SUMS.txt` na página de download do seu site!

### Caminho B — Gratuito para projetos Open Source (GPL-3.0): SignPath Foundation
Como o EasyR é código aberto sob licença **GPL-3.0** e hospedado no GitHub:
- A **SignPath Foundation** (**https://signpath.org/**) oferece **certificado de assinatura digital (Code Signing) gratuito** para projetos open-source legítimos!
- Com o instalador assinado via SignPath + GitHub Actions, o alerta de "Editor Desconhecido" desaparece e o SmartScreen passa a construir reputação ligada ao seu certificado.

### Caminho C — Pago (quando/se quiser certificado próprio com seu nome/CNPJ)
- **Microsoft Trusted Signing** (~US\$ 9,99/mês, exige CNPJ/MEI ou organização): assina automaticamente no build e já nasce com reputação imediata no SmartScreen do Windows 10/11.

---

## 3. Como gerar o instalador na sua máquina

1. Instale o **Inno Setup 6** (gratuito e oficial): **https://jrsoftware.org/isdl.php**
2. Dê um clique duplo em [`build_instalador.bat`](../build_instalador.bat) na raiz do projeto.
3. O script automaticamente:
   - roda todos os testes automatizados;
   - compila `dist\EasyR\EasyR.exe`;
   - gera o instalador `dist_installer\EasyR_Setup_v1.1.0.exe`;
   - gera `dist_installer\SHA256SUMS.txt`.

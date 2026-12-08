; ==============================================================================
; EasyR — Script do Instalador Windows (Inno Setup 6)
; ==============================================================================
; Caracteristicas de seguranca e confiabilidade:
;  - Instalacao por usuario (PrivilegesRequired=lowest) por padrao: nao exige
;    senha de Administrador em laboratorios de universidade e reduz alertas UAC.
;  - Empacota a pasta --onedir do PyInstaller (sem UPX e sem descompactacao em
;    %TEMP% a cada clique), reduzindo drasticamente falsos positivos no Defender.
;  - Suporta os 4 idiomas do EasyR (Portugues BR, Ingles, Espanhol e Alemao).
; ==============================================================================

#define MyAppName "EasyR"
#define MyAppVersion "1.1.0"
#define MyAppPublisher "Neivaldo Messias M. Ribeiro Junior"
#define MyAppURL "https://github.com/NeivaldoJr/EasyR"
#define MyAppExeName "EasyR.exe"

[Setup]
AppId={{8E3C6F2A-7C91-4B5D-9E12-4F8A2D6C1B09}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=..\LICENSE
OutputDir=..\dist_installer
OutputBaseFilename=EasyR_Setup_v{#MyAppVersion}
SetupIconFile=..\icone_easyr.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName} {#MyAppVersion}
Compression=lzma2/normal
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; Por padrao instala para o usuario atual (sem exigir Admin), mas permite escolher todos os usuarios
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
VersionInfoVersion={#MyAppVersion}.0
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription=Instalador do EasyR — Gerador de Scripts Estatisticos em R
VersionInfoCopyright=Copyright (c) 2026 {#MyAppPublisher} (GPL-3.0)
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\dist\EasyR\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\EasyR\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

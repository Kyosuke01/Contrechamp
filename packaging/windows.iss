; Installe Contrechamp pour l'utilisateur en cours, sans droits d'administrateur. Ses films, dans son dossier Contrechamp, ne sont jamais touchés.
[Setup]
AppId={{8B0C2F5E-6D0B-4C1C-9C4E-3E1C1B7F7A52}
AppName=Contrechamp
AppVersion={#Version}
AppPublisher=Kyosuke01
AppPublisherURL=https://github.com/Kyosuke01/Contrechamp
DefaultDirName={autopf}\Contrechamp
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
DisableDirPage=yes
DisableReadyPage=yes
CloseApplications=force
SourceDir=..
OutputDir=dist
OutputBaseFilename=Contrechamp-{#Version}-windows
SetupIconFile=build\icone.ico
WizardImageFile=build\bande.png
WizardSmallImageFile=build\logo.png
; Sans ces deux lignes, un Windows en mode sombre affiche les images d'Inno Setup
WizardImageFileDynamicDark=build\bande.png
WizardSmallImageFileDynamicDark=build\logo.png
WizardSmallImageBackColor=none
UninstallDisplayIcon={app}\Contrechamp.exe
WizardStyle=modern dynamic
SolidCompression=yes

[Languages]
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\Contrechamp\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "LICENSE"; DestDir: "{app}"
Source: "LICENSE-lucide"; DestDir: "{app}"

[Icons]
Name: "{autoprograms}\Contrechamp"; Filename: "{app}\Contrechamp.exe"
Name: "{autodesktop}\Contrechamp"; Filename: "{app}\Contrechamp.exe"

[Run]
Filename: "{app}\Contrechamp.exe"; Description: "Ouvrir Contrechamp"; Flags: nowait postinstall skipifsilent; BeforeInstall: AttendPython
; Une mise à jour silencieuse ferme Contrechamp : elle le rouvre s'il était ouvert.
Filename: "{app}\Contrechamp.exe"; Flags: nowait skipifnotsilent; Check: EtaitOuvert; BeforeInstall: AttendPython

[UninstallRun]
; Un Contrechamp resté ouvert garderait ses fichiers : la désinstallation serait incomplète.
Filename: "{sys}\taskkill.exe"; Parameters: "/F /IM Contrechamp.exe"; Flags: runhidden; RunOnceId: "Fermer"

[Code]
var
  Ouvert: Boolean;

function InitializeSetup: Boolean;
var
  Code: Integer;
begin
  Ouvert := Exec(ExpandConstant('{cmd}'), '/C tasklist /FI "IMAGENAME eq Contrechamp.exe" | find /I "Contrechamp.exe"', '', SW_HIDE, ewWaitUntilTerminated, Code) and (Code = 0);
  Result := True;
end;

function EtaitOuvert: Boolean;
begin
  Result := Ouvert;
end;

{ Juste après la copie, Windows peut encore tenir python3xx.dll : Contrechamp s'ouvrirait sur une erreur. }
procedure AttendPython;
var
  Trouve: TFindRec;
  Essais: Integer;
begin
  if not FindFirst(ExpandConstant('{app}\_internal\python3??.dll'), Trouve) then
    Exit;
  FindClose(Trouve);
  for Essais := 1 to 100 do
    try
      TFileStream.Create(ExpandConstant('{app}\_internal\') + Trouve.Name, fmOpenRead or fmShareExclusive).Free;
      Exit;
    except
      Sleep(100);
    end;
end;

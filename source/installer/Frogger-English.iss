Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#define Brand "Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix"
#ifdef NoROM
 #define WithROM 0
#else
 #define WithROM 1
#endif
#if WithROM
 #define Edition "With ROM"
 #define Suffix "With-ROM"
#else
 #define Edition "Without ROM"
 #define Suffix "Without-ROM"
#endif
#define WorkRoot "..\..\work\installer-en"

[Setup]
AppId={{38BEA371-258C-4E53-994F-584111F91D00}
AppName={#Brand}
AppVersion=1.0.8
AppVerName={#Brand} 1.0.8
AppPublisher=edremix
AppComments=English {#Edition} installer
DefaultDirName={localappdata}\Programs\FroggerHyperArcadeHD
DisableDirPage=no
DefaultGroupName=Frogger Hyper Arcade HD Edition
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
SourceDir=..\..
#ifdef WorkspaceTest
CreateUninstallRegKey=no
OutputDir=..\..\work\installer-en\test-setups
#else
OutputDir=..\releases\english-installers
#endif
OutputBaseFilename=Frogger-Hyper-Arcade-HD-Edition-1.0.8-Setup-{#Suffix}
SetupIconFile=branding\frogger-app.ico
UninstallDisplayIcon={app}\Frogger-Launcher.exe
VersionInfoVersion=1.0.8.0
VersionInfoProductName={#Brand}
VersionInfoDescription={#Brand} - {#Edition}
WizardStyle=modern
WizardSizePercent=115
Compression=lzma2/normal
SolidCompression=yes
CloseApplications=no
RestartApplications=no
#if !WithROM
ExtraDiskSpaceRequired=1073741824
#endif

[Languages]
Name: english; MessagesFile: compiler:Default.isl

[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts:"; Flags: unchecked

[Files]
#if !WithROM
Source: "{#WorkRoot}\support\RomIntegrator.exe"; DestDir: "{tmp}"; Flags: dontcopy
Source: "{#WorkRoot}\support\RomIntegrator.exe.config"; DestDir: "{tmp}"; Flags: dontcopy
Source: "{#WorkRoot}\support\rom-manifest.json"; DestDir: "{tmp}"; Flags: dontcopy
Source: "{#WorkRoot}\support\graphics-pack.json"; DestDir: "{tmp}"; Flags: dontcopy
Source: "{#WorkRoot}\support\*.fgpatch.gz"; DestDir: "{tmp}"; Flags: dontcopy solidbreak
#endif
Source: "{#WorkRoot}\common\*"; DestDir: "{app}"; Excludes: "branding\reference\*,branding\generation.json,branding\README.md,graphics-pack\*"; Flags: ignoreversion recursesubdirs createallsubdirs
#if WithROM
Source: "{#WorkRoot}\game-data\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "docs\en\INSTALLATION-WITH-ROM.md"; DestDir: "{app}"; DestName: "INSTALLATION-SETUP.md"; Flags: ignoreversion
Source: "{#WorkRoot}\INSTALLATION-WITH-ROM.txt"; DestDir: "{app}"; DestName: "INSTALLATION-SETUP.txt"; Flags: ignoreversion
#else
Source: "{tmp}\game-staging\assets\*"; DestDir: "{app}\assets"; Flags: external ignoreversion recursesubdirs createallsubdirs; Check: PreparedDataReady
Source: "{tmp}\game-staging\assets-enhanced\*"; DestDir: "{app}\assets-enhanced"; Flags: external ignoreversion recursesubdirs createallsubdirs; Check: PreparedDataReady
Source: "docs\en\INSTALLATION-WITHOUT-ROM.md"; DestDir: "{app}"; DestName: "INSTALLATION-SETUP.md"; Flags: ignoreversion
Source: "{#WorkRoot}\INSTALLATION-WITHOUT-ROM.txt"; DestDir: "{app}"; DestName: "INSTALLATION-SETUP.txt"; Flags: ignoreversion
#endif

#ifndef WorkspaceTest
[Icons]
Name: "{group}\Frogger HD Launcher"; Filename: "{app}\Frogger-Launcher.exe"; WorkingDir: "{app}"; IconFilename: "{app}\branding\frogger-app.ico"
Name: "{group}\Installation and setup"; Filename: "{app}\INSTALLATION-SETUP.txt"
Name: "{group}\Uninstall Frogger HD Edition"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Frogger HD Edition"; Filename: "{app}\Frogger-Launcher.exe"; WorkingDir: "{app}"; IconFilename: "{app}\branding\frogger-app.ico"; Tasks: desktopicon

#endif

[Run]
Filename: "{app}\Frogger-Launcher.exe"; Description: "Launch Frogger HD Launcher"; Flags: nowait postinstall skipifsilent
Filename: "{app}\INSTALLATION-SETUP.txt"; Description: "Open the English installation and setup guide"; Flags: shellexec postinstall skipifsilent unchecked

[Code]
#if !WithROM
var
  SourceKind: TInputOptionWizardPage;
  RomFile: TInputFileWizardPage;
  RomFolder: TInputDirWizardPage;
  SupportReady, GamePrepared: Boolean;

function QuoteArgument(Value: String): String;
begin
  Value := RemoveBackslashUnlessRoot(Value);
  if (Length(Value) > 0) and (Value[Length(Value)] = '\') then Value := Value + '\';
  Result := '"' + Value + '"';
end;

function GameSource: String;
begin
  if SourceKind.SelectedValueIndex = 0 then Result := Trim(RomFile.Values[0])
  else Result := Trim(RomFolder.Values[0]);
end;

procedure ExtractSupport;
begin
  if SupportReady then exit;
  ExtractTemporaryFile('RomIntegrator.exe');
  ExtractTemporaryFile('RomIntegrator.exe.config');
  ExtractTemporaryFile('rom-manifest.json');
  ExtractTemporaryFile('graphics-pack.json');
  SupportReady := True;
end;

function RunIntegrator(Mode, Destination: String): String;
var
  Source, Params, Report: String;
  ErrorText: AnsiString;
  Code: Integer;
begin
  Result := '';
  Source := GameSource;
  if (Source = '') or (Pos('"', Source) > 0) or
     ((not FileExists(Source)) and (not DirExists(Source))) then begin
    Result := 'Please select an existing Xbox Live Arcade package or extracted game folder.';
    exit;
  end;
  ExtractSupport;
  Report := ExpandConstant('{tmp}\rom-result.txt');
  DeleteFile(Report);
  Params := Mode + ' ' + QuoteArgument(Source);
  if Destination <> '' then Params := Params + ' ' + QuoteArgument(Destination);
  Params := Params + ' ' + QuoteArgument(Report);
  if not Exec(ExpandConstant('{tmp}\RomIntegrator.exe'), Params, ExpandConstant('{tmp}'), SW_HIDE, ewWaitUntilTerminated, Code) then begin
    Result := 'The ROM integration tool could not start. Install the .NET Framework 4.8 runtime and try again.';
    exit;
  end;
  if Code <> 0 then begin
    Result := 'ROM verification or integration failed.';
    if LoadStringFromFile(Report, ErrorText) then Result := UTF8Decode(ErrorText);
  end;
end;

function PreparedDataReady: Boolean;
begin
  Result := GamePrepared;
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := ((PageID = RomFile.ID) and (SourceKind.SelectedValueIndex <> 0)) or
            ((PageID = RomFolder.ID) and (SourceKind.SelectedValueIndex <> 1));
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var Error: String;
begin
  Result := True;
  if WizardSilent then exit;
  if ((CurPageID = RomFile.ID) and (SourceKind.SelectedValueIndex = 0)) or
     ((CurPageID = RomFolder.ID) and (SourceKind.SelectedValueIndex = 1)) then begin
    Error := RunIntegrator('validate', '');
    Result := Error = '';
    if not Result then MsgBox(Error, mbError, MB_OK);
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if GamePrepared then exit;
  ExtractSupport;
  #include "extract-patches.iss"
  Result := RunIntegrator('prepare', ExpandConstant('{tmp}\game-staging'));
  GamePrepared := Result = '';
end;
#endif

procedure InitializeWizard;
begin
  WizardForm.WelcomeLabel1.Caption := 'Frogger Hyper Arcade HD Edition';
  WizardForm.WelcomeLabel2.Caption := '{#Brand}' + #13#10 + #13#10 +
    'Version 1.0.8 - {#Edition}' + #13#10 + #13#10 +
#if WithROM
    'This installer includes the game data and HD graphics pack.';
#else
    'This installer asks for your original XBLA package or extracted game folder, verifies it, and integrates the game data during installation.';
  SourceKind := CreateInputOptionPage(wpSelectDir, 'Game data source',
    'Choose where setup should read your original game data.',
    'The supported build is Frogger - Hyper Arcade Edition (World), title ID 584111F9.', True, False);
  SourceKind.Add('Xbox Live Arcade package file');
  SourceKind.Add('Extracted game folder');
  SourceKind.SelectedValueIndex := 0;
  RomFile := CreateInputFilePage(SourceKind.ID, 'Select your ROM package',
    'Locate the original Xbox Live Arcade game package.',
    'The file may have no extension. ISO, ZIP and emulator save files are not supported. Validation may take a moment.');
  RomFile.Add('ROM package:', 'Xbox Live Arcade package|*.*', '');
  RomFolder := CreateInputDirPage(RomFile.ID, 'Select extracted game data',
    'Choose the folder containing default.xex and Media.',
    'Select the unmodified original data, not assets-enhanced. Setup will verify the files.', False, '');
  RomFolder.Add('Extracted game folder:');
  RomFile.Values[0] := ExpandConstant('{param:ROMFILE|}');
  RomFolder.Values[0] := ExpandConstant('{param:ROMDIR|}');
  if RomFolder.Values[0] <> '' then SourceKind.SelectedValueIndex := 1;
#endif
end;


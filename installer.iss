#ifndef AppVersion
  #define AppVersion "dev"
#endif

[Setup]
AppId=Antiwell
AppName=Antiwell
AppVersion={#AppVersion}
AppPublisher=LiteBands-Pro
DefaultDirName={autopf}\Antiwell
DefaultGroupName=Antiwell
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=dist
OutputBaseFilename=antiwell_setup
SetupIconFile=AppIcon.ico
UninstallDisplayIcon={app}\Antiwell.exe
LicenseFile=LICENSE.md
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "dist\Antiwell.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Antiwell"; Filename: "{app}\Antiwell.exe"
Name: "{autodesktop}\Antiwell"; Filename: "{app}\Antiwell.exe"; Tasks: desktopicon

; The Windows installer. The game is called OathBlood. `Blood.exe`, the folder, the key and the name of this file stay as they
; were: installed games update themselves by these names.
; `pack/release` calls it. For one user, so Windows doesn't ask for an administrator.
Unicode true
!include MUI2.nsh
!include FileFunc.nsh
Var unpack
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Blood-game"
Name "OathBlood"
OutFile "${OUT}"
RequestExecutionLevel user
; Else Windows makes the letters bigger as a picture, and they blur.
ManifestDPIAware true
; Blood's own compiler installs itself into Programs\Blood.
InstallDir "$LOCALAPPDATA\Programs\Blood-game"
InstallDirRegKey HKCU "${KEY}" "InstallLocation"
; The pictures and sounds are packed already.
SetCompress off
VIProductVersion "${VERSION}.0"
VIAddVersionKey ProductName "OathBlood"
VIAddVersionKey FileDescription "OathBlood Setup"
VIAddVersionKey FileVersion "${VERSION}"
VIAddVersionKey LegalCopyright ""
!define MUI_ICON "${ICON}"
!define MUI_UNICON "${ICON}"
!define MUI_FINISHPAGE_RUN "$INSTDIR\Blood.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Play OathBlood"
!define MUI_WELCOMEFINISHPAGE_BITMAP "${PICTURE}"
!define MUI_PAGE_CUSTOMFUNCTION_PRE update
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

; An update goes where the last one went, without asking.
Function update
  IfFileExists "$INSTDIR\Blood.exe" 0 +2
    Abort
FunctionEnd

; `/S /NCRC /UNPACK` is the game updating itself (game/update.blood): only unpack, into `new` beside this file. The game
; does the rest, because a running program can be renamed, but not overwritten.
Function .onInit
  StrCpy $unpack 0
  ${GetParameters} $0
  ClearErrors
  ${GetOptions} $0 "/UNPACK" $1
  IfErrors +2
    StrCpy $unpack 1
FunctionEnd

Section "OathBlood" game
  StrCmp $unpack 1 0 ours
    RMDir /r "$EXEDIR\new"
    SetOutPath "$EXEDIR\new"
    Goto files
  ; A folder with anything else in it isn't ours to clear, so the game gets one inside.
  ours:
  IfFileExists "$INSTDIR\Blood.exe" retry
  IfFileExists "$INSTDIR\data\units.txt" retry
  ${DirState} "$INSTDIR" $0
  IntCmp $0 1 0 retry retry
    StrCpy $INSTDIR "$INSTDIR\Blood-game"
    Goto ours
  ; A running game can't be replaced.
  retry:
  IfFileExists "$INSTDIR\Blood.exe" 0 fresh
  ClearErrors
  Delete "$INSTDIR\Blood.exe"
  IfErrors 0 fresh
    MessageBox MB_RETRYCANCEL "OathBlood is still running. Close it, then try again." /SD IDCANCEL IDRETRY retry
    Abort
  fresh:
  RMDir /r "$INSTDIR\data"
  SetOutPath "$INSTDIR"
  files:
  ClearErrors
  File /r "${APP}/*"
  StrCmp $unpack 1 0 whole
    IfErrors 0 +2
      SetErrorLevel 3
    Goto end
  whole:
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$SMPROGRAMS\OathBlood.lnk" "$INSTDIR\Blood.exe"
  ; Its name up to 0.3.0.
  Delete "$SMPROGRAMS\Blood.lnk"
  WriteRegStr HKCU "${KEY}" "DisplayName" "OathBlood"
  WriteRegStr HKCU "${KEY}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${KEY}" "Publisher" "DotJberg"
  SectionGetSize ${game} $0
  WriteRegDWORD HKCU "${KEY}" "EstimatedSize" $0
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\Blood.exe"
  WriteRegStr HKCU "${KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "${KEY}" "QuietUninstallString" '"$INSTDIR\Uninstall.exe" /S'
  WriteRegDWORD HKCU "${KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
  end:
SectionEnd

; Saves are in %LOCALAPPDATA%\blood-game and stay.
Section Uninstall
  Delete "$INSTDIR\Blood.exe"
  RMDir /r "$INSTDIR\data"
  ; What an update may have left.
  RMDir /r "$INSTDIR\new"
  RMDir /r "$INSTDIR\data.old"
  Delete "$INSTDIR\Blood.exe.old"
  Delete "$INSTDIR\Blood-update.exe"
  RMDir /r "$INSTDIR\data.bad"
  Delete "$INSTDIR\Blood.exe.bad"
  Delete "$INSTDIR\trial"
  Delete "$INSTDIR\ready"
  Delete "$INSTDIR\failed"
  Delete "$INSTDIR\held"
  Delete "$INSTDIR\patch"
  Delete "$INSTDIR\lock"
  Delete "$INSTDIR\room"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\OathBlood.lnk"
  Delete "$SMPROGRAMS\Blood.lnk"
  DeleteRegKey HKCU "${KEY}"
SectionEnd

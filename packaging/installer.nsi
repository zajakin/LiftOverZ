; Установщик LiftOverZ для Windows (NSIS 3).
;   makensis -DAPP_VERSION=1.0.3 packaging\installer.nsi
; Берёт из папки win\ (в корне репозитория) однофайловые сборки PyInstaller LiftOverZ.exe (графическая)
; и LiftOverZ-cli.exe (консольная) и создаёт LiftOverZ-windows-installation.exe в корне репозитория.
; Тексты лицензий ставятся в папку licenses (licenses\*.txt репозитория и условия UCSC из chains\);
; страница лицензии показывает installer-license.txt (при тихой установке /S её нет).
; makensis переходит в папку скрипта, поэтому все пути ниже — относительно packaging\.

Unicode true
SetCompressor /SOLID lzma

!define APP_NAME "LiftOverZ"
!ifndef APP_VERSION
  !define APP_VERSION "0.0.0"
!endif
!define PUBLISHER "Pawel Zayakin"
!define GUI_EXE "LiftOverZ.exe"
!define CLI_EXE "LiftOverZ-cli.exe"
!define UNINST_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}"

!include "FileFunc.nsh"

; Версия — в заголовке окна установщика и в свойствах файла: в имени файла релиза её нет.
Name "${APP_NAME} ${APP_VERSION}"
OutFile "..\LiftOverZ-windows-installation.exe"
InstallDir "$PROGRAMFILES64\${APP_NAME}"
InstallDirRegKey HKLM "Software\${APP_NAME}" "Install_Dir"
RequestExecutionLevel admin

; Значок установщика и деинсталлятора; ярлыки и «Приложения» берут значок из LiftOverZ.exe
Icon "..\assets\liftoverz.ico"
UninstallIcon "..\assets\liftoverz.ico"

VIProductVersion "${APP_VERSION}.0"
VIAddVersionKey "ProductName" "${APP_NAME}"
VIAddVersionKey "CompanyName" "${PUBLISHER}"
VIAddVersionKey "FileDescription" "${APP_NAME} installer"
VIAddVersionKey "FileVersion" "${APP_VERSION}"
VIAddVersionKey "ProductVersion" "${APP_VERSION}"
VIAddVersionKey "LegalCopyright" "2026 ${PUBLISHER}"

Function .onInit
    SetRegView 64
FunctionEnd

Function un.onInit
    SetRegView 64
FunctionEnd

; Пользователь может выбрать любую папку. Чтобы деинсталлятор (RMDir /r) никогда не удалил чужие файлы,
; программа всегда ставится в папку с именем LiftOverZ: если выбранная папка называется иначе,
; добавляется подпапка.
Function EnsureAppFolder
    StrLen $0 "\${APP_NAME}"
    StrCpy $1 $INSTDIR "" -$0
    StrCmp $1 "\${APP_NAME}" +2 0
        StrCpy $INSTDIR "$INSTDIR\${APP_NAME}"
FunctionEnd

Function dirLeave
    Call EnsureAppFolder
FunctionEnd

; Только ASCII: текстовый файл без BOM NSIS читает в кодировке системы
LicenseData "installer-license.txt"
LicenseText "Please read the license terms of ${APP_NAME} and of the built-in UCSC chain files." "I Agree"

Page license
Page directory "" "" dirLeave
Page instfiles

UninstPage uninstConfirm
UninstPage instfiles

Section "MainSection" SEC01
    ; При тихой установке (/S /D=...) страницы выбора папки нет — та же проверка имени папки здесь.
    Call EnsureAppFolder
    ; Ярлыки — для всех пользователей: программа ставится в Program Files для всех.
    SetShellVarContext all
    SetOutPath "$INSTDIR"
    WriteRegStr HKLM "Software\${APP_NAME}" "Install_Dir" "$INSTDIR"

    File "..\win\${GUI_EXE}"
    File "..\win\${CLI_EXE}"
    File "/oname=LICENSE.txt" "..\LICENSE"
    ; Тексты лицензий (они же — внутри программы, кнопка «О программе»)
    SetOutPath "$INSTDIR\licenses"
    File "..\licenses\*.txt"
    SetOutPath "$INSTDIR\licenses\chains"
    File "..\chains\README*.txt"
    File "..\chains\UCSC-EULA.pdf"
    SetOutPath "$INSTDIR"

    WriteUninstaller "$INSTDIR\uninstall.exe"

    ; «Программы и компоненты»
    WriteRegStr HKLM "${UNINST_KEY}" "DisplayName" "${APP_NAME}"
    WriteRegStr HKLM "${UNINST_KEY}" "DisplayVersion" "${APP_VERSION}"
    WriteRegStr HKLM "${UNINST_KEY}" "Publisher" "${PUBLISHER}"
    WriteRegStr HKLM "${UNINST_KEY}" "DisplayIcon" "$INSTDIR\${GUI_EXE}"
    WriteRegStr HKLM "${UNINST_KEY}" "InstallLocation" "$INSTDIR"
    WriteRegStr HKLM "${UNINST_KEY}" "URLInfoAbout" "https://github.com/zajakin/LiftOverZ"
    WriteRegStr HKLM "${UNINST_KEY}" "UninstallString" '"$INSTDIR\uninstall.exe"'
    WriteRegStr HKLM "${UNINST_KEY}" "QuietUninstallString" '"$INSTDIR\uninstall.exe" /S'
    WriteRegDWORD HKLM "${UNINST_KEY}" "NoModify" 1
    WriteRegDWORD HKLM "${UNINST_KEY}" "NoRepair" 1
    ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
    IntFmt $0 "0x%08X" $0
    WriteRegDWORD HKLM "${UNINST_KEY}" "EstimatedSize" "$0"

    ; Ярлыки в «Пуске» и на Рабочем столе
    CreateDirectory "$SMPROGRAMS\${APP_NAME}"
    CreateShortcut "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk" "$INSTDIR\${GUI_EXE}"
    CreateShortcut "$SMPROGRAMS\${APP_NAME}\Uninstall ${APP_NAME}.lnk" "$INSTDIR\uninstall.exe"
    CreateShortcut "$DESKTOP\${APP_NAME}.lnk" "$INSTDIR\${GUI_EXE}"
SectionEnd

Section "Uninstall"
    SetShellVarContext all
    Delete "$DESKTOP\${APP_NAME}.lnk"
    Delete "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk"
    Delete "$SMPROGRAMS\${APP_NAME}\Uninstall ${APP_NAME}.lnk"
    RMDir "$SMPROGRAMS\${APP_NAME}"

    StrLen $0 "\${APP_NAME}"
    StrCpy $1 $INSTDIR "" -$0
    StrCmp $1 "\${APP_NAME}" removeAll removeKnown
removeAll:
    RMDir /r "$INSTDIR"
    Goto removeDone
removeKnown:
    ; Папка установки называется иначе: удаляем только файлы самой программы, а не всю папку.
    Delete "$INSTDIR\${GUI_EXE}"
    Delete "$INSTDIR\${CLI_EXE}"
    Delete "$INSTDIR\LICENSE.txt"
    Delete "$INSTDIR\licenses\chains\README*.txt"
    Delete "$INSTDIR\licenses\chains\UCSC-EULA.pdf"
    RMDir "$INSTDIR\licenses\chains"
    Delete "$INSTDIR\licenses\*.txt"
    RMDir "$INSTDIR\licenses"
    Delete "$INSTDIR\uninstall.exe"
    RMDir "$INSTDIR"
removeDone:

    DeleteRegKey HKLM "${UNINST_KEY}"
    DeleteRegKey HKLM "Software\${APP_NAME}"
SectionEnd

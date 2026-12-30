# PSVR2Toolkit Installer

A very simple installer for [PSVR2Toolkit](https://github.com/BnuuySolutions/PSVR2Toolkit)

# Usage
>Open the Installer's exe
> 
> Configure the installation directory (if needed, if you installed the psvr2 app to its default directory this isn't needed)
> 
> Press the "Install" button!
>

# Building

Prerequisties:
>python 3.14
> 
> uv

Run: 
```bash
uv sync
```
To build to an exe:
```bash
uv run python -m nuitka --onefile --windows-console-mode=disable --include-package=cryptography --include-package=flet --include-package=flet_desktop --include-package-data=flet --output-filename=PSVR2TK-Installer.exe main.py
```

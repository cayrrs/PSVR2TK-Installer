from pathlib import Path
import flet as ft
from flet.controls.material import expansion_tile

import backend
import os
import asyncio

def main(page: ft.Page):
    page.window.width = 1000
    page.window.height = 600
    page.title = "PSVR2Toolkit Installer"
    filepathinput = ft.TextField(label = "Install Directory", value = backend.getfilepath() or "")
    installbutton = ft.Button(content = "Install", on_click = lambda e: tryinstall(filepathinput.value))
    page.add(ft.Container(ft.Column(
        controls=[
            ft.Text("PSVR2Toolkit Installer",size = 35, weight = ft.FontWeight.BOLD)
            ,ft.Container(height=30),
            installbutton,
            filepathinput],
        horizontal_alignment = ft.CrossAxisAlignment.CENTER,
        tight = True,
    ),alignment = ft.Alignment.CENTER, expand = True,padding=ft.Padding.only(top=-100),))
    status = ft.Text("Installing...")

    def set_status(msg):
        status.value = msg
        page.update()

    async def close_app(e):
        await page.window.close()

    async def tryinstall(directory):
        if directory and os.path.exists(directory):
            if (Path(directory) / "driver_playstation_vr2_orig.dll").exists():
                raisealreadyinstalledpopup()
                return
            path = filepathinput.value
            show_loading()
            page.update()
            loop = asyncio.get_running_loop()
            report = lambda msg: loop.call_soon_threadsafe(set_status, msg)
            try:
                await asyncio.to_thread(backend.install, path, report)
            except Exception as e:
                page.show_dialog(ft.AlertDialog(
                    title = ft.Text("Installation Failed"),
                    content = ft.Text(f"Exception during installation: {e}"),
                    actions = [ft.TextButton("Close", on_click = close_app)]
                ))
                return
            page.show_dialog(ft.AlertDialog(
                modal = True,
                title = ft.Text("Installation Finished"),
                content = ft.Text("Toolkit has successfully installed!"),
                actions = [ft.TextButton("Exit", on_click = close_app)],
            ))
        else:
            raiseinvaliddirectorypopoup(directory)

    def show_loading():
        page.controls.clear()
        page.add(ft.Stack(
            expand=True,
            controls=[
                ft.Container(
                    alignment=ft.Alignment.TOP_CENTER,
                    padding=ft.Padding.only(top=60),
                    content=ft.Text("Please Wait.", size=32),
                ),
                ft.Container(
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        tight=True,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[ft.ProgressBar(width=300), status],
                    ),
                ),
            ],
        ))
    async def reinstall(directory):
        page.pop_dialog()
        await asyncio.to_thread(backend.uninstall, directory)
        await tryinstall(directory)


    def raiseinvaliddirectorypopoup(directory):
       page.show_dialog(ft.AlertDialog(
           title = ft.Text("Invalid Directory"),
           content = ft.Text(f"The directory: {directory} is invalid. \nChoose a new directory."),
           actions = [ft.TextButton("OK", on_click = lambda e: page.pop_dialog())]
       ))

    def raisealreadyinstalledpopup():
        page.show_dialog(ft.AlertDialog(
            title = ft.Text("Already Installed"),
            content = ft.Text("There is already a Toolkit installation. Would you like to uninstall it, then install?\nDeclining will close the installer."),
            actions = [ft.TextButton("No", on_click = close_app),ft.TextButton("Yes", on_click = lambda e: reinstall(filepathinput.value))]
        ))



ft.run(main)
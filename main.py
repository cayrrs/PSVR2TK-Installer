from pathlib import Path
import flet as ft
from flet.controls.material import expansion_tile
import backend
import os
import asyncio

STEAM_FILE_PATH = r"C:\Program Files (x86)\Steam\steamapps\common\PlayStation VR2 App\SteamVR_Plug-In\bin\win64"
TOOLKIT_URL = "https://github.com/BnuuySolutions/PSVR2Toolkit"

def main(page: ft.Page):
    page.window.width = 700
    page.window.height = 600
    page.window.resizable = False
    page.title = "PSVR2Toolkit Installer"
    page.add(ft.Row(controls=[ft.Icon(ft.Icons.VRPANO, size=60), ft.Text(value="PSVR2 Toolkit Installer", size=40)]))
    file_picker = ft.FilePicker()


    async def browse(e):
        chosen = await file_picker.get_directory_path(dialog_title="Select the PSVR2 Driver folder")
        if chosen:
            pathField.value = chosen
            refresh()

    def refresh():
        global branch
        state = backend.verifyFilePath(pathField.value)
        icon, color, text = {
            "ready": (ft.Icons.CHECK_CIRCLE, ft.Colors.GREEN, "Driver found. Ready to install."),
            "installed": (ft.Icons.INFO, ft.Colors.AMBER, "Toolkit is already installed here."),
            "unknown": (ft.Icons.ERROR, ft.Colors.RED, "No Driver found.")
        }[state]
        statusText.value = text
        statusIcon.icon = icon
        statusIcon.color = color
        installButton.disabled = state == "unknown"
        installButton.content = "Reinstall" if state == "installed" else "Install"
        uninstallButton.disabled = state != "installed"
        branch = branchButtons.selected
        page.update()

    async def close_app():
        await page.window.close()

    def set_status(msg):
        statusText.value = msg
        page.update()

    def set_busy(busy):
        pathField.disabled = busy
        browseButton.disabled = busy
        installButton.disabled = busy
        loadingBar.visible = busy
        uninstallButton.disabled = busy

    async def run_install(directory, reinstall = False):
        set_busy(True)
        statusIcon.icon = ft.Icons.DOWNLOADING
        statusIcon.color = ft.Colors.PRIMARY
        statusText.value = "Starting..."
        page.update()
        loop = asyncio.get_running_loop()
        report = lambda msg: loop.call_soon_threadsafe(set_status, msg)
        try:
            if reinstall:
                report("Removing old installation...")
                await asyncio.to_thread(backend.uninstall, directory)
            await asyncio.to_thread(backend.install, directory, report, branch=branch)
        except Exception as ex:
            set_busy(False)
            refresh()
            page.show_dialog(ft.AlertDialog(
                title=ft.Text("Installation failed"),
                content=ft.Text(str(ex), selectable=True),
                actions=[ft.TextButton("OK", on_click=lambda e: page.pop_dialog())],
            ))
            return
        loadingBar.visible = False
        statusIcon.icon = ft.Icons.CHECK_CIRCLE
        statusIcon.color = ft.Colors.GREEN
        set_status("Toolkit installed successfully.")
        installButton.content = "Exit"
        installButton.disabled = False
        installButton.on_click = close_app
        page.update()

    async def confirm_reinstall(e):
        page.pop_dialog()
        await run_install(pathField.value, True)


    async def on_install():
        state = backend.verifyFilePath(pathField.value)
        if state == "ready":
            await run_install(pathField.value, False)
        elif state == "installed":
            page.show_dialog(ft.AlertDialog(
                modal=True,
                title=ft.Text("Reinstall Toolkit?"),
                content=ft.Text("Everything in this folder will be deleted, except the original driver."),
                actions=[
                    ft.TextButton("Cancel", on_click=lambda e: page.pop_dialog()),
                    ft.FilledButton("Reinstall", on_click=confirm_reinstall)
                ]
            ))

    def on_uninstall():
        backend.uninstall(pathField.value)
        refresh()

    def handle_branch_change(e: ft.Event[ft.SegmentedButton]):
        refresh()

    pathField = ft.TextField(label="Toolkit Installation Path", expand=True)
    browseButton = ft.IconButton(icon=ft.Icons.FOLDER_OPEN, tooltip="Browse", on_click=browse)
    statusIcon = ft.Icon(ft.Icons.CHECK_CIRCLE, color=ft.Colors.GREEN)
    statusText = ft.Text("")
    installButton = ft.FilledButton("Install", height=48, expand=True, on_click=on_install)
    uninstallButton = ft.OutlinedButton("Uninstall", height=48, on_click=on_uninstall)
    loadingBar = ft.ProgressBar(visible=False)
    if (backend.verifyFilePath(STEAM_FILE_PATH) != "unknown"):
        pathField.value = STEAM_FILE_PATH
    branchButtons = ft.SegmentedButton(on_change=handle_branch_change,selected={"Stable"},segments=[ft.Segment("Stable", label=ft.Text("Stable"), icon=ft.Icon(ft.Icons.CHECK_CIRCLE)), ft.Segment("Experimental", label=ft.Text("Experimental"), icon=ft.Icon(ft.Icons.INFO))])

    page.add(ft.Card(content=ft.Container(
        padding=20,
        content=ft.Column(
            controls=[
                ft.Row([pathField, browseButton]),
                ft.Row([statusIcon, statusText]),
                branchButtons,
                loadingBar
            ],
            tight = True,
            spacing = 14,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )),
        ft.Container( # spacer
            expand=True
        ),
        ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            expand=True,
            controls=[
                ft.Row(
                    controls=[
                        installButton,
                        uninstallButton
                    ],
                ),
                ft.Row(
                    ft.TextButton("Toolkit Github", url=TOOLKIT_URL, expand=True, height=70)
                ) 
            ]
        )
    )
    refresh()



ft.run(main)
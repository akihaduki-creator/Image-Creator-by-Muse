@echo off
rem Image Creator one-click launch (no console window)
rem Starts server.py (in this folder) with ComfyUI bundled pythonw.exe.
rem If your ComfyUI is elsewhere, set COMFYUI_PYTHON to its pythonw.exe path.
rem ComfyUI and llama-server are also auto-started hidden by server.py,
rem and the browser opens automatically.
rem To stop: use the close button at the top right of the page.
rem For a completely hidden launch, run launch_hidden.vbs instead.
if not defined COMFYUI_PYTHON set "COMFYUI_PYTHON=C:\ComfyUI_windows_portable\python_embeded\pythonw.exe"
start "" "%COMFYUI_PYTHON%" "%~dp0server.py"

@echo off
rem Image Creator one-click launch
rem Starts server.py (in this folder) minimized with ComfyUI bundled Python.
rem If your ComfyUI is elsewhere, set COMFYUI_PYTHON to its python.exe path.
rem ComfyUI and llama-server are also auto-started minimized by server.py,
rem and the browser opens automatically.
rem The minimized windows must stay open while in use (closing them stops the app).
rem To stop: use the close button at the top right of the page,
rem or restore the "Image Creator" window from the taskbar and press Ctrl+C.
if not defined COMFYUI_PYTHON set "COMFYUI_PYTHON=C:\ComfyUI_windows_portable\python_embeded\python.exe"
start /min "Image Creator" "%COMFYUI_PYTHON%" "%~dp0server.py"

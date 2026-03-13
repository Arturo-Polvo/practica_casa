Set WshShell = CreateObject("WScript.Shell")

WshShell.Run _
"""C:\Users\LENOVO\AppData\Local\Microsoft\WindowsApps\python.exe"" " & _
"""C:\Users\LENOVO\AppData\Local\Programs\Python\Python314\Scripts\streamlit.exe"" run " & _
"""C:\Users\LENOVO\Documents\dashboard_equipos\app.py"" " & _
"--server.port 8501 --server.address 0.0.0.0", 0

Set WshShell = Nothing
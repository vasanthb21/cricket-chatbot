Set objShell = CreateObject("WScript.Shell")
' Run the backend silently (0 means hide window)
folderPath = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
objShell.Run "cmd.exe /c cd /d """ & folderPath & "\backend"" && python api.py", 0, False

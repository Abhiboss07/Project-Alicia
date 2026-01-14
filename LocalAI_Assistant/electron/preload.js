const { contextBridge, ipcRenderer } = require('electron')

contextBridge.exposeInMainWorld('electronAPI', {
  minimizeWindow: () => ipcRenderer.invoke('minimize-window'),
  closeWindow: () => ipcRenderer.invoke('close-window'),
  moveWindow: (direction) => ipcRenderer.invoke('move-window', direction),
  moveWindowBy: (deltaX, deltaY) => ipcRenderer.invoke('move-window-by', deltaX, deltaY),
  platform: process.platform
})

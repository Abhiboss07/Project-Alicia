const { app, BrowserWindow, Tray, Menu, globalShortcut, ipcMain } = require('electron')
const path = require('path')

let mainWindow
let tray
let currentPosition = { x: 0, y: 0 }

const createWindow = () => {
  const { screen } = require('electron')
  const primaryDisplay = screen.getPrimaryDisplay()
  const { width, height } = primaryDisplay.workAreaSize

  // Desktop mascot size - optimized for full body view
  const windowWidth = 420
  const windowHeight = 650
  const xPos = width - windowWidth - 20
  const yPos = height - windowHeight - 10

  currentPosition = { x: xPos, y: yPos }

  mainWindow = new BrowserWindow({
    width: windowWidth,
    height: windowHeight,
    x: xPos,
    y: yPos,
    frame: false,
    transparent: true,
    alwaysOnTop: true,
    resizable: false,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    backgroundColor: '#00000000'
  })

  mainWindow.loadURL('http://localhost:5173')
  mainWindow.setMenuBarVisibility(false)

  mainWindow.on('closed', () => { mainWindow = null })

  // Make window draggable
  mainWindow.on('move', () => {
    const pos = mainWindow.getPosition()
    currentPosition = { x: pos[0], y: pos[1] }
  })
}

const createTray = () => {
  tray = new Tray(path.join(__dirname, 'icon.png'))
  const contextMenu = Menu.buildFromTemplate([
    { label: 'Show Alicia', click: () => mainWindow?.show() },
    { label: 'Hide', click: () => mainWindow?.hide() },
    { type: 'separator' },
    { label: 'Quit', click: () => app.quit() }
  ])
  tray.setContextMenu(contextMenu)
  tray.on('click', () => mainWindow?.isVisible() ? mainWindow.hide() : mainWindow.show())
}

// Movement animation
function animateMoveTo(targetX, targetY, duration = 1000) {
  if (!mainWindow) return

  const startPos = mainWindow.getPosition()
  const startX = startPos[0]
  const startY = startPos[1]
  const startTime = Date.now()

  const animate = () => {
    const elapsed = Date.now() - startTime
    const progress = Math.min(elapsed / duration, 1)

    // Easing function (ease in-out)
    const eased = progress < 0.5
      ? 2 * progress * progress
      : -1 + (4 - 2 * progress) * progress

    const currentX = startX + (targetX - startX) * eased
    const currentY = startY + (targetY - startY) * eased

    mainWindow.setPosition(Math.round(currentX), Math.round(currentY))

    if (progress < 1) {
      setTimeout(animate, 16) // ~60fps
    } else {
      currentPosition = { x: targetX, y: targetY }
    }
  }

  animate()
}

app.whenReady().then(() => {
  createWindow()
  createTray()
  globalShortcut.register('CommandOrControl+Shift+A', () => mainWindow?.show())
})

app.on('will-quit', () => globalShortcut.unregisterAll())

// IPC Handlers
ipcMain.handle('minimize-window', () => mainWindow?.minimize())
ipcMain.handle('close-window', () => mainWindow?.hide())

ipcMain.handle('move-window-by', (event, deltaX, deltaY) => {
  if (!mainWindow) return
  const pos = mainWindow.getPosition()
  mainWindow.setPosition(pos[0] + deltaX, pos[1] + deltaY)
})

ipcMain.handle('move-window', (event, command) => {
  if (!mainWindow) return

  const { screen } = require('electron')
  const { width, height } = screen.getPrimaryDisplay().workAreaSize
  const windowBounds = mainWindow.getBounds()

  let targetX = currentPosition.x
  let targetY = currentPosition.y

  switch (command) {
    case 'center':
      targetX = (width - windowBounds.width) / 2
      targetY = (height - windowBounds.height) / 2
      break
    case 'left':
      targetX = 20
      break
    case 'right':
      targetX = width - windowBounds.width - 20
      break
    case 'top':
      targetY = 20
      break
    case 'bottom':
      targetY = height - windowBounds.height - 20
      break
    case 'top-left':
      targetX = 20
      targetY = 20
      break
    case 'top-right':
      targetX = width - windowBounds.width - 20
      targetY = 20
      break
    case 'bottom-left':
      targetX = 20
      targetY = height - windowBounds.height - 20
      break
    case 'bottom-right':
      targetX = width - windowBounds.width - 20
      targetY = height - windowBounds.height - 20
      break
  }

  animateMoveTo(targetX, targetY, 800)
})

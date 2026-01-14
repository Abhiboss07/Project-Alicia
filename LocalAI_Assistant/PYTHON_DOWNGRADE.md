# Python 3.11 Downgrade Guide

## Step 1: Uninstall Python 3.13
1. Press `Win + R`, type `appwiz.cpl`, press Enter
2. Find "Python 3.13.x" in the list
3. Right-click → Uninstall
4. Follow the uninstaller prompts

## Step 2: Download Python 3.11.9
1. Visit: https://www.python.org/downloads/release/python-3119/
2. Scroll to "Files" section
3. Download: **Windows installer (64-bit)** 
   - Direct link: `https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe`

## Step 3: Install Python 3.11
1. Run the downloaded installer
2. **IMPORTANT**: Check ☑ "Add Python 3.11 to PATH"
3. Click "Install Now"
4. Wait for installation to complete

## Step 4: Verify Installation
Open PowerShell and run:
```powershell
python --version
```
Should show: `Python 3.11.9`

## Step 5: Reinstall Project Dependencies
Navigate to your project and run setup:
```powershell
cd d:\Alicia\LocalAI_Assistant
.\setup_all.bat
```

This will reinstall all packages with MediaPipe support!

---

**After completing these steps, come back and I will continue with the enhancements!**

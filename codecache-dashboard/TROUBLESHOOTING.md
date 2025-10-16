# CodeCache Dashboard - Troubleshooting Guide

## Common Installation Issues

### 1. aiohttp Build Error on Windows

**Error:** `Microsoft Visual C++ 14.0 or greater is required`

**Solutions:**
1. **Use the simplified requirements (Recommended):**
   ```bash
   cd backend
   pip install -r requirements-simple.txt
   ```

2. **Install Visual Studio Build Tools:**
   - Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
   - Install "C++ build tools" workload

3. **Use pre-compiled wheels:**
   ```bash
   pip install --only-binary=all aiohttp
   ```

### 2. Node.js/npm Issues

**Error:** `'npm' is not recognized`

**Solution:**
- Install Node.js from https://nodejs.org
- Ensure npm is in your PATH

### 3. Python Version Issues

**Error:** `Python 3.8+ required`

**Solution:**
- Install Python 3.8+ from https://python.org
- Ensure Python is in your PATH

### 4. Port Already in Use

**Error:** `Address already in use`

**Solutions:**
1. **Change ports in config.py:**
   ```python
   BACKEND_PORT = 5001  # Change from 5000
   FRONTEND_PORT = 3001  # Change from 3000
   ```

2. **Kill existing processes:**
   ```bash
   # Windows
   netstat -ano | findstr :5000
   taskkill /PID <PID> /F
   
   # Linux/Mac
   lsof -ti:5000 | xargs kill -9
   ```

## Runtime Issues

### 1. Database Connection Errors

**Error:** `database is locked`

**Solution:**
- Ensure no other process is using the database
- Check file permissions on the database file

### 2. WebSocket Connection Issues

**Error:** `WebSocket connection failed`

**Solutions:**
1. Check firewall settings
2. Ensure both backend and frontend are running
3. Check browser console for CORS errors

### 3. Cache Directory Issues

**Error:** `Permission denied`

**Solution:**
- Ensure the cache directory is writable
- On Windows, run as administrator if needed

## Performance Issues

### 1. Slow Dashboard Loading

**Solutions:**
1. Reduce cache size in config.py
2. Limit the number of displayed items
3. Use database indexes

### 2. High Memory Usage

**Solutions:**
1. Reduce CACHE_SIZE_GB in config.py
2. Enable more aggressive cleanup
3. Monitor with system tools

## Development Issues

### 1. Hot Reload Not Working

**Solution:**
- Ensure FLASK_ENV=development is set
- Check file watching permissions

### 2. Import Errors

**Solution:**
- Ensure all dependencies are installed
- Check Python path and virtual environment

## Getting Help

1. Check the logs in the console output
2. Enable debug mode in config.py
3. Check browser developer tools for frontend errors
4. Verify all services are running on correct ports

## Quick Fixes

### Reset Everything
```bash
# Windows
install-windows.bat

# Linux/Mac
./install.sh
```

### Clean Install
```bash
# Remove node_modules and reinstall
rm -rf frontend/node_modules
cd frontend && npm install

# Remove Python cache
rm -rf backend/__pycache__
rm -rf backend/*.pyc
```

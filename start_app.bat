@echo off
echo 启动文献引用格式化工具...
echo 请在浏览器中访问 http://localhost:5000
echo.

REM 检查Python是否可用
python --version >nul 2>&1
if %errorlevel% == 0 (
    echo 使用python命令启动...
    python run.py
    goto :eof
)

REM 如果python不可用，尝试使用py启动
py --version >nul 2>&1
if %errorlevel% == 0 (
    echo 使用py命令启动...
    py run.py
    goto :eof
)

REM 如果都不可用，提示用户
echo 错误：未找到Python解释器
echo 请确保已安装Python并将其添加到系统PATH环境变量中
echo 或从Microsoft Store安装Python
pause
@echo off
chcp 65001 >nul
echo 启动 Open-Previs 本地导演可视化工作台 (http://127.0.0.1:8787)...
start "" http://127.0.0.1:8787
python "C:\Users\Administrator\Videos\OpenPrevis\workbench\server.py"
pause

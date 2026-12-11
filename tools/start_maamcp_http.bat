@echo off
chcp 65001 >nul
echo Starting MaaMCP (Streamable HTTP on http://127.0.0.1:18765/mcp)...
python -c "from maa_mcp.main import mcp; mcp.run(transport='streamable-http', host='127.0.0.1', port=18765)"
pause

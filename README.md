# Shopping-agent-langchain-

## React shopping chat

Set GROQ_API_KEY in the root .env file. From PowerShell in the project directory, run

```powershell
python -m pip install -r requirements.txt
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
python server.py
```

Open http://127.0.0.1:8000. For hot reload, also run npm.cmd --prefix frontend run dev and open the Vite URL.

The browser stores the last 20 chats locally. Each request sends up to five preceding exchanges to the agent. If the agent fails, local keyword search uses only the latest message. Checkout is simulated.

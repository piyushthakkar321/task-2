import os
import sys
from flask import Flask, request, jsonify, render_template_string

# The required ADK and MCP imports for Track 2!
from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

app = Flask(__name__)

# 1. Setup MCP Toolset to run our local mcp_server.py
mcp_tool = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable, 
            args=["mcp_server.py"]
        )
    )
)

# 2. Setup the ADK Agent
agent = LlmAgent(
    model="gemini-2.5-flash",
    name="Zoo_Agent",
    instruction="You are a helpful Zoo Guide. Use the get_animal_info tool to look up animals when asked.",
    tools=[mcp_tool]
)

# The Web Interface
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head><title>ADK + MCP Zoo Agent</title><style>body { font-family: Arial; max-width: 600px; margin: 40px auto; padding: 20px; }</style></head>
<body>
    <h2>🦁 Zoo Guide Agent (Built with ADK & MCP)</h2>
    <p>Ask me about a lion, elephant, or penguin!</p>
    <input type="text" id="inputText" style="width: 80%; padding: 10px;" placeholder="Tell me about the lion...">
    <button onclick="ask()" style="padding: 10px;">Ask Agent</button>
    <p><strong>Agent Response:</strong> <span id="resultText"></span></p>

    <script>
        function ask() {
            const text = document.getElementById('inputText').value;
            document.getElementById('resultText').innerText = "Agent is querying the MCP Server...";
            fetch('/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text })
            })
            .then(res => res.json())
            .then(data => { document.getElementById('resultText').innerText = data.response || data.error; });
        }
    </script>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def index():
    return render_template_string(HTML_PAGE)

@app.route('/chat', methods=['POST'])
def chat():
    user_msg = request.json.get('message', '')
    try:
        # Pass the message to the ADK agent
        response = agent.run(user_msg)
        
        # Extract text from the ADK response
        response_text = str(response)
        if hasattr(response, 'text'): response_text = response.text
        elif hasattr(response, 'content'): response_text = response.content
            
        return jsonify({"response": response_text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
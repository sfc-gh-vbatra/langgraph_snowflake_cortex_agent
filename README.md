# LangGraph + Snowflake Cortex Agents Integration

A production-ready integration of [LangGraph](https://github.com/langchain-ai/langgraph) with [Snowflake Cortex Agents](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents), enabling AI-powered data analysis workflows.

Based on the Medium article by Fabian Hernandez: ["Empowering LangGraph — Snowflake Cortex Agents as a Modular Tool"](https://medium.com/snowflake/empowering-langgraph-snowflake-cortex-agents-as-a-modular-tool-6c1277c3a3fa)

## 🎯 Features

- ✅ **LangGraph Orchestration**: Intelligent routing between LLM reasoning and Snowflake data queries
- ✅ **Dual Authentication**: Support for both OAuth tokens and RSA key-pair authentication
- ✅ **Streaming Responses**: Real-time Server-Sent Events (SSE) parsing from Snowflake API
- ✅ **LangChain Integration**: Drop-in `BaseTool` implementation for easy integration
- ✅ **Two Demo Modes**: Full LangGraph orchestration or direct Snowflake calls
- ✅ **Verbose Logging**: See exactly how LangGraph makes decisions

## 🏗️ Architecture

### Mode 1: Full LangGraph Orchestration (`main.py`)

```
┌─────────────┐
│ User Query  │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│  OpenAI LLM         │  ← Analyzes query
│  (Orchestrator)     │  ← Decides tool usage
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  LangGraph          │  ← Manages workflow
│  State Machine      │  ← Routes execution
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Snowflake Cortex    │  ← Executes queries
│ Agent (Tool)        │  ← Returns data
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ LLM Synthesizes     │  ← Formats response
│ Final Answer        │  ← Natural language
└─────────────────────┘
```

### Mode 2: Direct Snowflake (`main_direct.py`)

```
User Query → Snowflake Cortex Agent → Response
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Snowflake account with Cortex Agents enabled
- (Optional) OpenAI API key for LangGraph orchestration

### 1. Clone the Repository

```bash
git clone https://github.com/sfc-gh-vbatra/langgraph_snowflake_cortex_agent.git
cd langgraph_snowflake_cortex_agent
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy the example configuration:

```bash
cp env.example .env
```

Edit `.env` with your credentials:

```bash
# Snowflake Configuration
SNOWFLAKE_ACCOUNT=your_account_id
SNOWFLAKE_AGENT_NAME=your_agent_name
SNOWFLAKE_DATABASE=your_database
SNOWFLAKE_SCHEMA=your_schema

# Choose ONE authentication method:

# Option A: Key-Pair (Recommended)
SNOWFLAKE_USER=your_username
SNOWFLAKE_PRIVATE_KEY_PATH=/path/to/rsa_key.p8

# Option B: OAuth Token
# SNOWFLAKE_TOKEN=your_oauth_token

# Optional: For LangGraph orchestration
# OPENAI_API_KEY=sk-proj-your-key
```

### 4. Set Up Authentication

#### Option A: Key-Pair Authentication (Recommended)

Generate RSA key pair:

```bash
# Generate private key
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out rsa_key.p8 -nocrypt

# Generate public key
openssl rsa -in rsa_key.p8 -pubout -out rsa_key.pub

# Display public key (copy this)
cat rsa_key.pub | grep -v "BEGIN PUBLIC KEY" | grep -v "END PUBLIC KEY" | tr -d '\n'
```

Add public key to Snowflake:

```sql
ALTER USER your_username SET RSA_PUBLIC_KEY='MIIBIjANBg...';
```

#### Option B: OAuth Token

See [Snowflake OAuth documentation](https://docs.snowflake.com/en/user-guide/oauth-intro) for token generation.

### 5. Run the Demo

**Option 1: LangGraph Orchestration** (requires OpenAI API key)

```bash
python main.py
```

**Option 2: Direct Snowflake** (no OpenAI needed)

```bash
python main_direct.py
```

## 📁 Project Structure

```
lanngraph_cortex_agents/
│
├── main.py                  # Full LangGraph orchestration with OpenAI
├── main_direct.py           # Direct Snowflake calls (no OpenAI)
│
├── snowflake_tool.py        # LangChain BaseTool for Snowflake Cortex Agent
├── snowflake_auth.py        # Authentication handlers (OAuth & Key-Pair)
│
├── test_connection.py       # Quick connection test utility
├── test_real_query.py       # Test with real data queries
│
├── requirements.txt         # Python dependencies
├── env.example              # Environment variables template
├── setup_keypair.sh         # Script to generate RSA keys
│
├── README.md                # This file
├── LANGGRAPH_FLOW.md        # Detailed LangGraph decision flow
└── .gitignore               # Git ignore rules
```

## 🔧 Core Components

### `SnowflakeAgentTool` (snowflake_tool.py)

LangChain `BaseTool` implementation that wraps the Snowflake Cortex Agent REST API.

**Key Features:**
- Asynchronous HTTP requests using `httpx`
- Server-Sent Events (SSE) streaming response parsing
- JWT token generation for key-pair authentication
- Proper error handling and retries

**API Endpoint:**
```
POST https://{account}.snowflakecomputing.com/api/v2/databases/{database}/schemas/{schema}/agents/{agent_name}:run
```

### `SnowflakeAuth` (snowflake_auth.py)

Authentication handler supporting:
1. **OAuth Token**: Direct token-based authentication
2. **Key-Pair**: JWT generation using RSA private keys

### LangGraph Integration (main.py)

Demonstrates how to:
- Create a LangGraph `StateGraph`
- Define agent nodes and tool nodes
- Implement conditional routing logic
- Handle tool calls and responses
- Maintain conversation state

## 🧪 Testing

### Test Connection

Verify your authentication and Snowflake connection:

```bash
python test_connection.py
```

### Test Real Queries

Run sample queries against your Cortex Agent:

```bash
python test_real_query.py
```

## 📊 Example Usage

### Interactive Mode

```bash
$ python main.py

================================================================================
LangGraph + Snowflake Cortex Agents Demo
================================================================================

🔐 Setting up authentication...
✓ Authentication: keypair
🔧 Creating Snowflake Agent Tool...
✓ Tool: snowflake_agent
  Agent: your_agent_name

🤖 Creating LangGraph orchestration...
✓ LangGraph agent ready!

📋 Available tools for LLM:
   • snowflake_agent: A tool to interact with Snowflake Cortex Agents for data analysis.

================================================================================
Interactive Mode - LangGraph orchestrating Snowflake Agent
================================================================================
The LLM will decide when to use the Snowflake tool
Type 'exit' to quit

📊 Your question: Who owns the car with VIN 4T1FZK44735?

🚀🚀🚀 STARTING LANGGRAPH WORKFLOW 🚀🚀🚀

================================================================================
🤔 LLM THINKING: Analyzing query and deciding on next action...
================================================================================

💡 LLM DECISION: Use Snowflake tool!
   Tool: snowflake_agent
   Input: {'input_text': 'Who owns the car with VIN 4T1FZK44735?'}

🔀 ROUTING: Proceeding to tool execution...

================================================================================
🔧 EXECUTING: Calling Snowflake Cortex Agent...
================================================================================
⏳ Waiting for Snowflake response (streaming)...

================================================================================
✅ SNOWFLAKE RESPONSE RECEIVED
================================================================================
Preview: The owner of the car with VIN 4T1FZK44735 is Sarah Martinez...

================================================================================
🤔 LLM THINKING: Analyzing query and deciding on next action...
================================================================================

💡 LLM DECISION: No tool needed, providing direct response

🔀 ROUTING: Done! Returning final answer to user

================================================================================
🎯 FINAL ANSWER (from LLM after processing Snowflake data):
================================================================================
The owner of the car with VIN 4T1FZK44735 is Sarah Martinez.

Contact Information:
- Email: sarah.martinez@email.com
- Phone: 555-234-5678
- Location: Los Angeles, California
================================================================================
```

## 🔍 How LangGraph Makes Decisions

The LLM analyzes each query and decides whether to use the Snowflake tool:

### ✅ Queries that USE Snowflake:
- "Who owns the car with VIN 4T1FZK44735?"
- "What service is recommended for this vehicle?"
- "Show me all customers in California"
- "What's the average order value?"

### ❌ Queries that SKIP Snowflake:
- "What's the weather today?" (not related to your data)
- "Hello, how are you?" (conversational)
- "What can you do?" (asking about capabilities)

See [LANGGRAPH_FLOW.md](LANGGRAPH_FLOW.md) for detailed decision flow visualization.

## 🔒 Security Best Practices

1. **Never commit `.env`**: The `.gitignore` file prevents this
2. **Use key-pair auth in production**: More secure than OAuth tokens
3. **Rotate keys regularly**: Generate new RSA key pairs periodically
4. **Encrypt private keys**: Use passphrase protection for `.p8` files
5. **Limit permissions**: Grant Snowflake user minimum required privileges

## 📚 API Reference

### Snowflake Cortex Agent API

**Endpoint:**
```
POST /api/v2/databases/{database}/schemas/{schema}/agents/{name}:run
```

**Request:**
```json
{
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "text",
          "text": "Your query here"
        }
      ]
    }
  ]
}
```

**Response:** Server-Sent Events (SSE) stream

```
event: response.text.delta
data: {"text": "Response chunk..."}

event: response.text.delta
data: {"text": "Another chunk..."}

event: response.done
data: {}
```

## 🛠️ Troubleshooting

### Authentication Errors

```
❌ Error: Must provide either 'token' or both 'user' and 'private_key_path'
```

**Solution:** Make sure your `.env` file has uncommented authentication lines:
```bash
SNOWFLAKE_USER=your_username
SNOWFLAKE_PRIVATE_KEY_PATH=/path/to/key.p8
```

### 401 Unauthorized

```
❌ Error: 401 Unauthorized
```

**Solutions:**
- Verify your RSA public key is added to Snowflake user
- Check that private key file path is correct
- Ensure JWT token is being generated properly

### 404 Not Found

```
❌ Error: 404 Not Found
```

**Solutions:**
- Verify agent name, database, and schema are correct
- Confirm the agent exists in Snowflake: `SHOW CORTEX SEARCH SERVICES;`
- Check account identifier format

### MFA Issues

```
❌ Error: MFA authentication is required
```

**Solution:** Use key-pair authentication instead of OAuth tokens (MFA blocks programmatic access)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📖 References

- [Medium Article](https://medium.com/snowflake/empowering-langgraph-snowflake-cortex-agents-as-a-modular-tool-6c1277c3a3fa) by Fabian Hernandez
- [Snowflake Cortex Agents Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangChain Tools](https://python.langchain.com/docs/modules/agents/tools/)
- [Snowflake Key-Pair Authentication](https://docs.snowflake.com/en/user-guide/key-pair-auth)

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- Fabian Hernandez for the original Medium article and architecture
- LangChain and LangGraph teams for the excellent frameworks
- Snowflake for Cortex Agents API

---

**⭐ If you find this project useful, please consider giving it a star!**

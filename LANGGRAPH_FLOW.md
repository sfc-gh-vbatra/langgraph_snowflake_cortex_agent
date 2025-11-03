# LangGraph Decision Flow Visualization

When you run `main.py`, you'll see the **complete LangGraph thinking process**:

## 🔄 The Flow

```
User Question
     ↓
┌────────────────────────────────────────────────────────┐
│  🚀 LANGGRAPH WORKFLOW STARTS                          │
└────────────────────────────────────────────────────────┘
     ↓
┌────────────────────────────────────────────────────────┐
│  🤔 LLM THINKING                                       │
│  • Analyzes the user's query                           │
│  • Considers available tools                           │
│  • Decides: Do I need the Snowflake tool?              │
└────────────────────────────────────────────────────────┘
     ↓
┌────────────────────────────────────────────────────────┐
│  💡 LLM DECISION                                       │
│                                                         │
│  Option A: "I need Snowflake data!"                    │
│    → Shows tool name & input                           │
│    → Routes to tool execution                          │
│                                                         │
│  Option B: "I can answer directly"                     │
│    → Shows preview of response                         │
│    → Skips to final answer                             │
└────────────────────────────────────────────────────────┘
     ↓
┌────────────────────────────────────────────────────────┐
│  🔀 ROUTING                                            │
│  LangGraph routes based on LLM decision                │
└────────────────────────────────────────────────────────┘
     ↓
     ├─── IF TOOL NEEDED ───────────────────────┐
     │                                           │
     ↓                                           │
┌────────────────────────────────────────────────────────┐
│  🔧 EXECUTING: Snowflake Cortex Agent                 │
│  • Authenticates with key-pair                         │
│  • Sends query to service_genie2                       │
│  • Streams response from Snowflake                     │
└────────────────────────────────────────────────────────┘
     ↓
┌────────────────────────────────────────────────────────┐
│  ✅ SNOWFLAKE RESPONSE RECEIVED                       │
│  • Shows preview of data returned                      │
└────────────────────────────────────────────────────────┘
     ↓
┌────────────────────────────────────────────────────────┐
│  🤔 LLM THINKING (Again)                              │
│  • Processes Snowflake data                            │
│  • Formulates natural language response               │
└────────────────────────────────────────────────────────┘
     │                                           │
     └───────────────────────────────────────────┘
                      ↓
┌────────────────────────────────────────────────────────┐
│  🔀 ROUTING: Done!                                     │
│  Returning final answer to user                        │
└────────────────────────────────────────────────────────┘
     ↓
┌────────────────────────────────────────────────────────┐
│  🎯 FINAL ANSWER                                       │
│  LLM's natural language response using Snowflake data  │
└────────────────────────────────────────────────────────┘
```

## 📝 Example Output

When you ask: **"Who owns the car with VIN 4T1FZK44735?"**

You'll see:

```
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
Preview: The car with VIN 4T1FZK44735 is owned by Lisa Simpson...

================================================================================
🤔 LLM THINKING: Analyzing query and deciding on next action...
================================================================================

💡 LLM DECISION: No tool needed, providing direct response

🔀 ROUTING: Done! Returning final answer to user

================================================================================
🎯 FINAL ANSWER (from LLM after processing Snowflake data):
================================================================================
The car with VIN 4T1FZK44735 is owned by Lisa Simpson, who lives at...
================================================================================
```

## 🎯 Key Observations

1. **First LLM Call**: Decides whether to use the Snowflake tool
2. **Tool Execution**: If needed, calls Snowflake and gets data
3. **Second LLM Call**: Processes the data and formats a natural response
4. **Routing Logic**: LangGraph orchestrates the flow between steps

## 💡 When LLM Uses vs. Skips the Tool

**Uses Snowflake Tool:**
- "Who owns the car with VIN 4T1FZK44735?" ✓
- "What service is recommended?" ✓
- "Show me customer data" ✓

**Skips Snowflake Tool:**
- "What's the weather today?" (not related to your data)
- "Hello, how are you?" (conversational)
- "What can you do?" (about capabilities)

The LLM is smart enough to only use the tool when it's actually needed!


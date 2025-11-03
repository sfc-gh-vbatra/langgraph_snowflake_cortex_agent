"""
Demo: LangGraph + Snowflake Cortex Agents

Based on Medium article by Fabian Hernandez:
"Empowering LangGraph — Snowflake Cortex Agents as a Modular Tool"

This demo uses LangGraph to orchestrate the Snowflake Agent as a tool.
"""

import os
import asyncio
from dotenv import load_dotenv

# LangGraph imports
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from typing import Annotated, Sequence, TypedDict

from snowflake_auth import create_auth_from_env
from snowflake_tool import SnowflakeAgentTool


# Define the agent state for LangGraph
class AgentState(TypedDict):
    """State definition for the LangGraph agent."""
    messages: Annotated[Sequence[BaseMessage], add_messages]


def create_langgraph_agent(snowflake_tool, model_name: str = "gpt-4o-mini"):
    """
    Create a LangGraph agent that uses the Snowflake tool.
    
    Args:
        snowflake_tool: The SnowflakeAgentTool instance
        model_name: The LLM model to use for orchestration
        
    Returns:
        A compiled LangGraph agent
    """
    # Initialize LLM with the Snowflake tool
    tools = [snowflake_tool]
    llm = ChatOpenAI(model=model_name, temperature=0)
    llm_with_tools = llm.bind_tools(tools)
    
    # Define the agent reasoning node
    def agent_node(state: AgentState):
        """Main agent node that decides whether to use tools."""
        messages = state["messages"]
        print("\n" + "="*80)
        print("🤔 LLM THINKING: Analyzing query and deciding on next action...")
        print("="*80)
        
        response = llm_with_tools.invoke(messages)
        
        # Show what the LLM decided
        if hasattr(response, "tool_calls") and response.tool_calls:
            print("\n💡 LLM DECISION: Use Snowflake tool!")
            print(f"   Tool: {response.tool_calls[0]['name']}")
            print(f"   Input: {response.tool_calls[0]['args']}")
        else:
            print("\n💡 LLM DECISION: No tool needed, providing direct response")
            if response.content:
                print(f"   Response preview: {response.content[:100]}...")
        
        return {"messages": [response]}
    
    # Define routing logic
    def should_continue(state: AgentState):
        """Decide whether to continue to tools or end."""
        messages = state["messages"]
        last_message = messages[-1]
        
        # If LLM decided to use tools, route to tools
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            print("\n🔀 ROUTING: Proceeding to tool execution...")
            return "tools"
        
        # Otherwise, we're done
        print("\n🔀 ROUTING: Done! Returning final answer to user")
        return "end"
    
    # Create the tool execution node with verbose output
    base_tool_node = ToolNode(tools)
    
    def tool_node(state: AgentState):
        """Wrapper around ToolNode to show tool execution."""
        print("\n" + "="*80)
        print("🔧 EXECUTING: Calling Snowflake Cortex Agent...")
        print("="*80)
        print("⏳ Waiting for Snowflake response (streaming)...\n")
        
        result = base_tool_node.invoke(state)
        
        # Show the tool result
        if result.get("messages"):
            tool_message = result["messages"][-1]
            if hasattr(tool_message, "content"):
                print("\n" + "="*80)
                print("✅ SNOWFLAKE RESPONSE RECEIVED")
                print("="*80)
                preview = tool_message.content[:200]
                print(f"Preview: {preview}{'...' if len(tool_message.content) > 200 else ''}\n")
        
        return result
    
    # Build the graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_node)
    
    # Set entry point
    workflow.set_entry_point("agent")
    
    # Add conditional edges
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": END
        }
    )
    
    # Add edge from tools back to agent
    workflow.add_edge("tools", "agent")
    
    # Compile and return
    return workflow.compile()


async def main_async():
    """Async main function."""
    load_dotenv()
    
    print("=" * 80)
    print("LangGraph + Snowflake Cortex Agents Demo")
    print("=" * 80)
    print()
    
    # Setup authentication
    print("🔐 Setting up authentication...")
    try:
        auth = create_auth_from_env()
        print(f"✓ Authentication: {auth.auth_method}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("\nMake sure your .env file has either:")
        print("  Option 1 (OAuth): SNOWFLAKE_ACCOUNT, SNOWFLAKE_TOKEN, SNOWFLAKE_AGENT_NAME")
        print("  Option 2 (Key-pair): SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_PRIVATE_KEY_PATH, SNOWFLAKE_AGENT_NAME")
        return
    
    # Create the Snowflake tool
    print("🔧 Creating Snowflake Agent Tool...")
    tool = SnowflakeAgentTool(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        agent_name=os.getenv("SNOWFLAKE_AGENT_NAME"),
        auth=auth,
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA")
    )
    print(f"✓ Tool: {tool.name}")
    print(f"  Agent: {tool.agent_name}")
    print()
    
    # Create the LangGraph agent with the Snowflake tool
    print("🤖 Creating LangGraph orchestration...")
    agent = create_langgraph_agent(tool)
    print("✓ LangGraph agent ready!")
    print()
    print("📋 Available tools for LLM:")
    print(f"   • {tool.name}: {tool.description}")
    print()
    
    # Interactive loop
    print("=" * 80)
    print("Interactive Mode - LangGraph orchestrating Snowflake Agent")
    print("=" * 80)
    print("The LLM will decide when to use the Snowflake tool")
    print("Type 'exit' to quit")
    print()
    
    while True:
        try:
            query = input("📊 Your question: ").strip()
            
            if query.lower() in ['exit', 'quit', 'q', '']:
                print("\n👋 Goodbye!")
                break
            
            print("\n" + "🚀"*40)
            print("STARTING LANGGRAPH WORKFLOW")
            print("🚀"*40)
            
            # Run through LangGraph (LLM orchestrates the Snowflake tool)
            initial_state = {"messages": [HumanMessage(content=query)]}
            result = agent.invoke(initial_state)
            
            # Extract and display the response
            final_messages = result.get("messages", [])
            if final_messages:
                last_message = final_messages[-1]
                if isinstance(last_message, AIMessage):
                    print("\n" + "="*80)
                    print("🎯 FINAL ANSWER (from LLM after processing Snowflake data):")
                    print("="*80)
                    print(last_message.content)
                    print("="*80)
                    print()
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}\n")


def main():
    """Synchronous wrapper."""
    asyncio.run(main_async())


if __name__ == "__main__":
    main()

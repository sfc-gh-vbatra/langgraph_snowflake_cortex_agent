"""
Direct Snowflake Agent Demo (No OpenAI orchestration)

Use this if you don't want OpenAI - just calls the Snowflake Agent directly.
"""

import os
import asyncio
from dotenv import load_dotenv
from snowflake_auth import create_auth_from_env
from snowflake_tool import SnowflakeAgentTool


async def main_async():
    """Async main function."""
    load_dotenv()
    
    print("=" * 80)
    print("Direct Snowflake Cortex Agent Demo (No OpenAI)")
    print("=" * 80)
    print()
    
    # Setup authentication
    print("🔐 Setting up authentication...")
    try:
        auth = create_auth_from_env()
        print(f"✓ Authentication: {auth.auth_method}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return
    
    # Create the tool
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
    print("✓ Ready! Calling Snowflake Agent directly (no LLM orchestration)")
    print()
    
    # Interactive loop
    print("=" * 80)
    print("Interactive Mode - Direct Snowflake Agent")
    print("=" * 80)
    print("Type 'exit' to quit")
    print()
    
    while True:
        try:
            query = input("📊 Your question: ").strip()
            
            if query.lower() in ['exit', 'quit', 'q', '']:
                print("\n👋 Goodbye!")
                break
            
            print("\n🔄 Processing...\n")
            
            # Call Snowflake directly
            result = await tool._ainvoke(query)
            
            print("=" * 80)
            print("📈 Response:")
            print("=" * 80)
            print(result)
            print("=" * 80)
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


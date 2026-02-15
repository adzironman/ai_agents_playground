from dotenv import load_dotenv

from ai_agents_playground.utils.http_client_wrapper import build_http_client
load_dotenv()

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from tavily import TavilyClient


tavily_client = TavilyClient()

@tool
def search(query: str) -> str:
    """
    Tool that searches over internet.
    Args:
        query (str): The search query.
    Returns:
        str: The search results.
    """

    print(f"Searching for: {query}")
    return tavily_client.search(query=query)

tools = [search]

# using langchain_tavily wrapper instead of custom tool definition
# tools = [TavilySearch()]

def main():
    http_client = build_http_client()
    llm = ChatOpenAI(http_client=http_client, model="gpt-5")
    agent = create_agent(model=llm, tools=tools)
    
    result = agent.invoke({"messages": HumanMessage(content="What is the weather in Tokyo?"), "system": "You are a helpful assistant that can search the internet to answer questions. Call search tool as less as possible."})
    print(result)

    http_client.close()


if __name__ == "__main__":
    main()


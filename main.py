from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from tools import search_tool,wiki_tool,save_tool

load_dotenv()

#response you want from LLM
class ResearchResponse(BaseModel):
    topic: str
    summary:str
    sources:list[str]
    tools_used:list[str]

llm = ChatGroq(model="llama-3.3-70b-versatile")
parser = PydanticOutputParser(pydantic_object=ResearchResponse)

system_prompt = f"""
You are a research assistant that will help generate a research paper.
Answer the user query and use necessary tools.
Wrap the output in this format and provide no other text
{parser.get_format_instructions()}
"""

# {chat_history} → MemorySaver handles this
memory = MemorySaver()

tools = [search_tool, wiki_tool,save_tool]
agent = create_react_agent(
    model=llm,
    tools=tools,
    prompt=system_prompt,
    checkpointer=memory, 

)
#verbose means to see thought process of an agent
query = input("What can I help you with research ")
config = {"configurable": {"thread_id": "session_1"}}
raw_response = agent.invoke({
    "messages": [("human", query)]},
    config=config,
)
response_text = raw_response["messages"][-1].content

try:
    structured_response = parser.parse(response_text)
    print(structured_response)
except Exception as e:
    print("Error parsing response", e, "Raw Response - ", raw_response)

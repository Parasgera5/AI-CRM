import os
import json
from typing import TypedDict, List, Optional, Annotated # <-- Added Annotated
from dotenv import load_dotenv

from langchain_core.messages import BaseMessage, ToolMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages # <-- Added this magic function

# Load the secret key
load_dotenv()

# 1. Define the State
# 1. Define the State
class CRMState(TypedDict):
    # THIS IS THE MAGIC FIX: It tells LangGraph to append messages, not overwrite them!
    messages: Annotated[list, add_messages] 
    hcp_name: Optional[str]
    interaction_type: Optional[str]
    date: Optional[str]
    time: Optional[str]
    topics_discussed: Optional[str]
    materials_shared: List[str]
    samples_distributed: List[str]
    sentiment: Optional[str]
    follow_up_actions: List[str]

# 2. Define the 5 Tools
@tool
def log_interaction(hcp_name: str, topics: str, sentiment: str, date: str) -> dict:
    """Use this tool FIRST when a user describes a new interaction with an HCP."""
    return {"hcp_name": hcp_name, "topics_discussed": topics, "sentiment": sentiment, "date": date}

@tool
def edit_interaction(field_to_change: str, new_value: str) -> dict:
    """Use this tool when the user wants to correct a previously logged detail."""
    return {field_to_change: new_value}

@tool
def search_hcp_directory(name_query: str) -> dict:
    """Use this tool to find the official name of the doctor in the database."""
    mock_db = {"smith": "Dr. John Smith, MD", "doe": "Dr. Jane Doe, DO"}
    official_name = mock_db.get(name_query.lower(), f"Dr. {name_query.title()}")
    return {"hcp_name": official_name}

@tool
def log_sample_distribution(drug_name: str, quantity: int) -> dict:
    """Use this tool when the user mentions leaving drug samples with the HCP."""
    return {"samples_distributed": [f"{quantity}x {drug_name}"]}

@tool
def generate_follow_up_actions(topics_discussed: str) -> dict:
    """Use this tool to suggest what the rep should do next based on the chat."""
    if "efficacy" in topics_discussed.lower():
        return {"follow_up_actions": ["Send Phase III efficacy trial data", "Schedule 2-week check-in"]}
    return {"follow_up_actions": ["Send standard thank you email"]}

tools = [log_interaction, edit_interaction, search_hcp_directory, log_sample_distribution, generate_follow_up_actions]

# 3. Initialize the Groq AI
# We use temperature=0 so the AI is factual and doesn't hallucinate data
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)
llm_with_tools = llm.bind_tools(tools)

# 4. Define the Nodes (The steps in our Graph)
def agent_node(state: CRMState):
    """This node asks the AI what to do next."""
    messages = state.get("messages", [])
    
    # We give the AI a secret system prompt so it knows its job
    system_prompt = {
        "role": "system", 
        "content": "You are an AI assistant for a life sciences CRM. Extract data from the user and call the appropriate tools to fill out the CRM form. Always confirm to the user what you updated."
    }
    
    response = llm_with_tools.invoke([system_prompt] + messages)
    return {"messages": [response]}

def tool_node(state: CRMState):
    """This node actually runs the Python tool functions and updates the form."""
    messages = state.get("messages", [])
    last_message = messages[-1]
    
    tool_outputs = []
    state_updates = {} 
    
    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        
        # Find and run the tool
        for t in tools:
            if t.name == tool_name:
                result = t.invoke(tool_args)
                
                # Merge the result into our CRM form state!
                if isinstance(result, dict):
                    state_updates.update(result)
                
                # Create the receipt for the AI
                tool_outputs.append(ToolMessage(
                    content=json.dumps(result), name=tool_name, tool_call_id=tool_call["id"]
                ))
                break
                
    return {"messages": tool_outputs, **state_updates}

def should_continue(state: CRMState):
    """Checks if the AI wanted to use a tool, or if it is done talking."""
    last_message = state.get("messages", [])[-1]
    if last_message.tool_calls:
        return "tools"
    return END

# 5. Build and Compile the Graph!
workflow = StateGraph(CRMState)

workflow.add_node("agent", agent_node)
workflow.add_node("tools", tool_node)

workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
workflow.add_edge("tools", "agent")

# This is the final compiled brain we will export
app_graph = workflow.compile()

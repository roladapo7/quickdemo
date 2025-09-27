from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from pydantic import BaseModel


load_dotenv()
llm = ChatOpenAI(model = "gpt-4o-2024-11-20")

class State (BaseModel):
    joke: str
    funny_or_not: bool
    reason: str

def joke (state: State) -> State:
    joke_maker_prompt = "You are an expert comedian, please make a joke, one sentence long."
    if hasattr (state, 'reason') and state.reason:
        joke_maker_prompt += f"\n Come up with another joke the previous one wasn't funny because:{state.reason}"
    structured_llm = llm.with_structured_output(schema=State)
    result = structured_llm.invoke(input=joke_maker_prompt)
    state.joke = result.joke
    return state

def rate_joke (state: State) -> State:
    Joke_rater_prompt = "You are an expert joke rater, rate the joke and give your reason for why its funny or not."
    structured_llm = llm.with_structured_output(schema=State)
    result = structured_llm.invoke(f"prompt={Joke_rater_prompt} \n joke={state.joke}")
    state.funny_or_not = result.funny_or_not
    state.reason = result.reason
    return state

def joke_router(state: State):
    response = state.funny_or_not
    if response:
        return END
    else:
        return "joke_maker"

def build_workflow():
  memory = MemorySaver()
  graph = StateGraph(State)
  graph.add_node("joke_maker", joke)
  graph.add_node("joke_rater", rate_joke)
  graph.add_edge("joke_maker", "joke_rater")
  graph.add_edge("joke_rater", END)
  graph.set_entry_point("joke_maker")

  return graph.compile(checkpointer=memory)

from src.agent import build_workflow, State
from langchain_core.runnables import RunnableConfig
import uuid

# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    thread_id = uuid.uuid4()
    config = RunnableConfig(configurable={'thread_id' : thread_id})
    workflow = build_workflow()
    result = workflow.invoke(
        State(
            joke="",
            funny_or_not=False,
            reason=""),
        config
    )
    print(result)


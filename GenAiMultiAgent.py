from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph,START,END
from typing import TypedDict 

api_key = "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"

llm=ChatOpenAI(api_key=api_key, model="gpt-4o")

class State(TypedDict):
    topic : str
    rounds: int
    arguements : list

def llm_call(role,prompt):
    response =llm.invoke(
        [
            ("system", "You are a professional debator " + role),
            ("user",prompt)
        ]
    )
    return response.content

def create_dialog(arg_list):
    str1=""
    for arg in arg_list:
        str1=str1+arg[0]+" : " +arg[1]
        return str1
    
def debator_pro(s):
    arguement=llm_call(
        f'You are supporter of the topic: {s["topic"]}, Also counter the opponents arguement , give your answer in 2 lines',
        f'This are previous arguemnets: {create_dialog(s["arguements"])},replay this '
        ) 
    args=s["arguements"]
    args.append(("pro",arguement))
    print("pro ::::",arguement)
    return {"arguements": args, "rounds": s["rounds"] + 1}

def debator_anti(s):
    arguement=llm_call(
        f'You are supporter of the topic: {s["topic"]}, Also counter the supporters arguement , give your answer in 2 lines' ,
        f'This are previous arguemnets: {create_dialog(s["arguements"])},Replay this '
        ) 
    args=s["arguements"]
    args.append(("anti",arguement))
    print("anti ::::",arguement)
    return {"arguements": args, "rounds": s["rounds"] + 1}

graph_debate=StateGraph(State)

def route(s):
    if s["rounds"] > 6 :
        return END
    elif s["rounds"] % 2 == 0:
        return "debator_pro"
    else:
        return "debator_anti"

graph_debate.add_node("debator_pro",debator_pro)
graph_debate.add_node("debator_anti",debator_anti)

graph_debate.add_edge(START, "debator_pro")
graph_debate.add_conditional_edges("debator_pro",route)
graph_debate.add_conditional_edges("debator_anti",route)

app=graph_debate.compile()

result=app.invoke(
    {
        "topic": "Will AI take human Jobs",
        "rounds": 0,
        "arguements": []
    }
)

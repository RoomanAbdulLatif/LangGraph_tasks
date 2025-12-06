from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Literal

class QuadState(TypedDict):
    a: int
    b: int
    c: int
    
    equation: str
    discriminant: float
    result: str
    
def show_equation(state: QuadState):
    equation= f'{state["a"]}x^2 + {state["b"]}x + {state["c"]} = 0'
    return {'equation': equation}
def show_dixcriminant(state: QuadState):
    a=state['a']
    b=state['b']
    c=state['c']
    discriminant=b**2 - 4*a*c
    
    return {'discriminant':discriminant}

def real_roots(state: QuadState):
    a=state['a']
    b=state['b']
    c=state['c']
    d=state['discriminant']
    root1=(-b + d**0.5)/(2*a)
    root2=(-b - d**0.5)/(2*a)
    result=f'The equation has two real roots: {root1} and {root2}.'
    return {'result':result}
def repeated_roots(state: QuadState):
    a=state['a']
    b=state['b']
    root=-b/(2*a)
    result=f'The equation has one repeated real root: {root}.'
    return {'result':result}
def no_real_roots(state:QuadState):
    result='The equation has no real roots.'
    return {'result':result}

def check_condition(state:QuadState)->Literal['real roots','repeated_roots','no real roots']:
    d=state['discriminant']
    if d>0:
        return 'real roots'
    elif d==0:
        return 'repeated_roots'
    else:
        return 'no real roots'

graph=StateGraph(QuadState)
graph.add_node("show equation",show_equation)
graph.add_node("show dixcriminant",show_dixcriminant)
graph.add_node("real roots",real_roots)
graph.add_node("repeated_roots",repeated_roots)
graph.add_node("no real roots",no_real_roots)

graph.add_edge(START,"show equation")
graph.add_edge("show equation","show dixcriminant")
graph.add_conditional_edges("show dixcriminant",check_condition)
graph.add_edge("real roots",END)
graph.add_edge("repeated_roots",END)
graph.add_edge("no real roots",END)
workflow=graph.compile()

initial_state={
    'a':1,
    'b':-3,
    'c':2
}

print(workflow.invoke(initial_state))
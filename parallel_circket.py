#parallel workflow
from langgraph.graph import StateGraph,START,END    
from typing import TypedDict

class BatsmanState(TypedDict):
    balls: int
    runs: int
    four: int
    six: int
    strike_rate: float
    bpd: float
    boundary_percentage: float
    summary: str

def calculate_strike_rate(state: BatsmanState) -> BatsmanState:
    balls = state['balls']
    runs = state['runs']
    state['strike_rate'] = (runs / balls) * 100 if balls > 0 else 0.0
    return {'strike_rate': state['strike_rate']}
def calculate_bpd(state: BatsmanState) -> BatsmanState:
    balls = state['balls']
    runs = state['runs']
    state['bpd'] = (runs / balls) if balls > 0 else 0.0
    return {'bpd': state['bpd']}
def calculate_boundary_percentage(state: BatsmanState) -> BatsmanState:
    runs = state['runs']
    four = state['four']
    six = state['six']
    boundary_runs = (four * 4) + (six * 6)
    state['boundary_percentage'] = (boundary_runs / runs) * 100 if runs > 0 else 0.0
    return {'boundary_percentage': state['boundary_percentage']}
def generate_summary(state: BatsmanState) -> BatsmanState:
    strike_rate = state['strike_rate']
    bpd = state['bpd']
    boundary_percentage = state['boundary_percentage']
    summary = (f"The batsman has a strike rate of {strike_rate:.2f}, "
               f"scoring an average of {bpd:.2f} runs per ball, "
               f"with {boundary_percentage:.2f}% of runs coming from boundaries.")
    state['summary'] = summary
    return state   
  
graph=StateGraph(BatsmanState)

graph.add_node('calculate_strike_rate',calculate_strike_rate )
graph.add_node('calculate_bpd', calculate_bpd)
graph.add_node('calculate_boundary_percentage', calculate_boundary_percentage)
graph.add_node('generate_summary', generate_summary)

graph.add_edge(START, 'calculate_strike_rate')
graph.add_edge(START, 'calculate_bpd')
graph.add_edge(START, 'calculate_boundary_percentage')
graph.add_edge('calculate_strike_rate', 'generate_summary')
graph.add_edge('calculate_bpd', 'generate_summary')
graph.add_edge('calculate_boundary_percentage', 'generate_summary')
graph.add_edge('generate_summary', END)

workflow=graph.compile()
initial_state={
    'balls': 60,
    'runs': 150,
    'four': 10,
    'six': 5
    
}   
final_state=workflow.invoke(initial_state)
print(final_state['summary'])

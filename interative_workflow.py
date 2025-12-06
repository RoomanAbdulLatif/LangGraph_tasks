from langchain_openai import AzureChatOpenAI
from typing import TypedDict,Literal
from langgraph.graph import StateGraph,START,END
from dotenv import load_dotenv
import os
from pydantic import BaseModel,Field

load_dotenv()

deployment=os.getenv("DEPLOYMENT_NAME")

model=AzureChatOpenAI(azure_deployment=deployment,temperature=0)

class PostEvaluator(BaseModel):
    feedback: str= Field(description="feedback for the post")
    approved: Literal['yes','no']=Field(description="whether the post is approved or not")
structured_model=model.with_structured_output(PostEvaluator)
class PostGeneratorState(TypedDict):
    topic: str
    response: str
    evaluator: PostEvaluator
    
def generate_post(state:PostGeneratorState)->PostGeneratorState:
    topic=state['topic']
    prompt=f'Generate a social media post about the following topic and I will post it on linkedIn that post should be audience engaged:\n{topic}'
    response=structured_model.invoke(prompt)
    state['response']=response
    return {'response':state['response']}

def evaluate_post(state: PostGeneratorState):
    response=state['response']
    prompt=f'evaluate the response and provide feedback on the post:\n{response}'
    evaluation=structured_model.invoke(prompt)
    state['evaluator']=evaluation
    return {'evaluator':state['evaluator']}
def optimize_post(state: PostGeneratorState):
    response=state['response']
    feedback=state['evaluator'].feedback
    prompt=f'optimize the following post based on the feedback provided:\nPost:{response}\nFeedback:{feedback}'
    optimized_response=structured_model.invoke(prompt)
    state['response']=optimized_response
    return {'response':state['response']}
def check_approval(state: PostGeneratorState)->Literal['optimize post',END]:
    approved=state['evaluator'].approved
    if approved=='no':
        return 'optimize post'
    else:
        return END

    
    
graph=StateGraph(PostGeneratorState)
graph.add_node("generate post",generate_post)
graph.add_node("evaluate post",evaluate_post)
graph.add_node("optimize post",optimize_post)

graph.add_edge(START,"generate post")
graph.add_edge("generate post","evaluate post")
graph.add_conditional_edges("evaluate post",check_approval)
graph.add_edge("optimize post","evaluate post")


work_flow=graph.compile()
initial_state={
    "topic":"The importance of AI in modern healthcare"
}
final_state=work_flow.invoke(initial_state)
print(final_state['response'])

    

   
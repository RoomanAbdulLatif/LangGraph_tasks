from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated
from langchain_openai import AzureChatOpenAI
from dotenv import load_dotenv
import os
from pydantic import BaseModel,Field
import operator

load_dotenv()

deployment = os.getenv("DEPLOYMENT_NAME")
model=AzureChatOpenAI(azure_deployment=deployment,temperature=0)

class EvaluationSchema(BaseModel):
    feedback: str = Field(description="Detailed feedback for the essay")
    score: int =Field(description="Score out of ten", ge=0,le=10)

structured_model=model.with_structured_output(EvaluationSchema)

class UpscState(TypedDict):
    essay: str
    coc_feedback: str
    dept_feedback: str
    language_feedback: str
    score: Annotated[list[int],operator.add] # here add is a reducer
    overall_feedback: str
    avg_score: float


def coc_evaluation(state:UpscState)->UpscState:
    essay=state['essay']
    prompt=f'Evaluate the following UPSC essay for content,organization and clarity:\n{essay}\nProvide detailed feedback and a score out of 10.'
    response=structured_model.invoke(prompt)
    state['coc_feedback']=response.feedback
    state['score']=[response.score]
    return {'coc_feedback':state['coc_feedback'],'score':state['score']}
def dept_evaluation(state:UpscState)->UpscState:
    essay=state['essay']
    prompt=f'Evaluate the following UPSC essay for depth and breadth of knowledge:\n{essay}\nProvide detailed feedback and a score out of 10.'
    response=structured_model.invoke(prompt)
    state['dept_feedback']=response.feedback
    state['score']=[response.score]
    return {'dept_feedback':state['dept_feedback'],'score':state['score']}
def language_evaluation(state:UpscState)->UpscState:
    essay=state['essay']
    prompt=f'Evaluate the following UPSC essay for grammar, vocabulary and overall language use:\n{essay}\nProvide detailed feedback and a score out of 10.'
    response=structured_model.invoke(prompt)
    state['language_feedback']=response.feedback
    state['score']=[response.score]
    return {'language_feedback':state['language_feedback'],'score':state['score']}
def aggregate(state:UpscState)->UpscState:
    total_score=sum(state['score'])
    avg_score=total_score/3
    state['avg_score']=avg_score
    overall_feedback=(f"Content, Organization and Clarity Feedback:\n{state['coc_feedback']}\n\n"
                      f"Depth and Breadth of Knowledge Feedback:\n{state['dept_feedback']}\n\n"
                      f"Language Feedback:\n{state['language_feedback']}\n\n"
                      f"Average Score: {avg_score:.2f} out of 10.")
    state['overall_feedback']=overall_feedback
    return {'avg_score':state['avg_score'],'overall_feedback':state['overall_feedback']}
graph= StateGraph(UpscState)
graph.add_node('coc_evaluation',coc_evaluation)
graph.add_node('dept_evaluation',dept_evaluation)
graph.add_node('language_evaluation',language_evaluation)
graph.add_node('aggregate',aggregate)
graph.add_edge(START,'coc_evaluation')
graph.add_edge(START,'dept_evaluation')
graph.add_edge(START,'language_evaluation')
graph.add_edge('coc_evaluation','aggregate')
graph.add_edge('dept_evaluation','aggregate')
graph.add_edge('language_evaluation','aggregate')
graph.add_edge('aggregate',END)

workflow=graph.compile()
initial_state={
    'essay':"""Artificial Intelligence (AI) has emerged as a transformative force in the modern world, revolutionizing various sectors and reshaping the way we live and work. The rapid advancements in AI technologies have led to significant improvements in efficiency, productivity, and innovation across industries such as healthcare, finance, transportation, and education. AI-powered systems are capable of analyzing vast amounts of data, identifying patterns, and making informed decisions, thereby enhancing operational capabilities and driving growth.        Moreover, AI has the potential to address complex global challenges, including climate change, disease management, and resource optimization. However, the widespread adoption of AI also raises important ethical considerations, such as data privacy, algorithmic bias, and the impact on employment. As we continue to integrate AI into our daily lives, it is crucial to establish robust regulatory frameworks and promote responsible AI development to ensure that its benefits are maximized while minimizing potential risks. In conclusion, AI stands as a powerful tool that can significantly contribute to societal progress, provided it is harnessed thoughtfully and ethically."""
}
final_state=workflow.invoke(initial_state)
print("Average Score:",final_state['avg_score'])
print("Overall Feedback:\n",final_state['overall_feedback'])
    
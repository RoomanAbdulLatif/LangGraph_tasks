#prompt chaining
#sequential workflow 
from langgraph.graph import StateGraph,START,END  
from typing import TypedDict
from langchain_openai import AzureChatOpenAI
from dotenv import load_dotenv
import os
load_dotenv()

deployment = os.getenv("DEPLOYMENT_NAME")
model = AzureChatOpenAI(
    azure_deployment=deployment,
    temperature=0)
class prompt_state(TypedDict):
    topic: str
    detail_outline: str
    blog: str
def create_outline(prompt_state)->prompt_state:
  title=prompt_state['topic']
  prompt=f'Generate a detailed outline on {title}'
  outline=model.invoke(prompt).content
  prompt_state['detail_outline']=outline
  return prompt_state


def create_blog(prompt_state)->prompt_state:
  title=prompt_state['topic']
  outline=prompt_state['detail_outline']
  prompt=f'Generate a blog on {title} and its outline is {outline}'
  blog=model.invoke(prompt).content
  prompt_state['blog']=blog
  return prompt_state

graph=StateGraph(prompt_state)

graph.add_node('create_outline', create_outline)
graph.add_node('create_blog', create_blog)

graph.add_edge(START, 'create_outline')
graph.add_edge('create_outline', 'create_blog')
graph.add_edge('create_blog', END)

workflow=graph.compile()
final_state=workflow.invoke({'topic':'Artificial Intelligence'})
print(final_state['detail_outline'])
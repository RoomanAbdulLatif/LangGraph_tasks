from langchain_openai import AzureChatOpenAI
from typing import TypedDict,Literal
from langgraph.graph import StateGraph,START,END
from dotenv import load_dotenv
import os 
from pydantic import BaseModel,Field

load_dotenv()

deployment=os.getenv("DEPLOYMENT_NAME")

model=AzureChatOpenAI(azure_deployment=deployment,temperature=0)

class SentimentSchema(BaseModel):
    sentiment: Literal['Positive','Negative'] = Field(description="Sentiment of the review")
structured_model_1=model.with_structured_output(SentimentSchema)
class DiagnosisSchema(BaseModel):
    tone: str = Field(description="Tone of the review")
    urgency: str = Field(description="Urgency level of the issue")
    issue_type: str = Field(description="Type of issue reported in the review")
structured_model_2=model.with_structured_output(DiagnosisSchema)
class ReviewResponseState(TypedDict):
    review: str
    sentiment: SentimentSchema
    diagnosis: DiagnosisSchema
    response: str

def analyze_sentiment(state:ReviewResponseState)->ReviewResponseState:
    review=state['review']
    prompt=f'Analyze the sentiment of the following customer review and classify it as Positive, Negative:\n{review}'
    sentiment=structured_model_1.invoke(prompt)
    state['sentiment']=sentiment
    return {'sentiment':state['sentiment']}

def diagnose_issue(state:ReviewResponseState)->ReviewResponseState:
    review=state['review']
    prompt=f'Diagnose the issue in the following customer review and provide tone,urgency and issue type:\n{review}'
    diagnosis =structured_model_2.invoke(prompt)
    state['diagnosis']=diagnosis
    return {'diagnosis':state['diagnosis']}

def neg_generate_response(state:ReviewResponseState)->ReviewResponseState:
    review=state['review']
    diagnosis=state['diagnosis']
    prompt=(f'The following customer review has been classified as Negative.\n'
            f'Review: {review}\n'
            f'Diagnosis: Tone: {diagnosis.tone}, Urgency: {diagnosis.urgency}, Issue Type: {diagnosis.issue_type}\n'
            f'Generate a professional and empathetic response addressing the customer\'s concerns.')
    response=model.invoke(prompt)
    state['response']=response
    return {'response':state['response']}

def pos_generate_response(state:ReviewResponseState)->ReviewResponseState:
    review=state['review']
    prompt=(f'The following customer review has been classified as Positive.\n'
            f'Review: {review}\n'
            f'Generate a warm and appreciative response thanking the customer for their feedback.')
    response=model.invoke(prompt)
    state['response']=response
    return {'response':state['response']}
def check_condition(state:ReviewResponseState)->Literal['diagnose issue','pos generate response']:
    sentiment=state['sentiment']
    if sentiment.sentiment=='Negative':
        return 'diagnose issue'
    else:
        return 'pos generate response'
graph=StateGraph(ReviewResponseState)
graph.add_node("analyze sentiment",analyze_sentiment)
graph.add_node("diagnose issue",diagnose_issue)
graph.add_node("neg generate response",neg_generate_response)
graph.add_node("pos generate response",pos_generate_response)

graph.add_edge(START,"analyze sentiment")
graph.add_conditional_edges("analyze sentiment",check_condition)
graph.add_edge("diagnose issue","neg generate response")
graph.add_edge("pos generate response",END)
graph.add_edge("neg generate response",END)

workflow=graph.compile()
initial_state={
    'review':"The product quality was terrible and the delivery was delayed by a week. I'm very disappointed with the service."
}
final_state=workflow.invoke(initial_state)
print(final_state)


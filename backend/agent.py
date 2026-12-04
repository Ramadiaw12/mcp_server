# File pour créer un agent pour le jeu de la vie
from langchain.agents import create_agent
from IPython.display import Markdown
from dotenv.ipython import load_dotenv


load_dotenv(override=True)

# simpel agent 
agent = create_agent(
    model="openai:gpt-4o", 
    tools=[],
    system_prompt= "You are a helpful assistant"
    )

response = agent.invoke(
    input={
        'messages':[
              {'role':'user', 'content':'My name is Mohamed'}
             ]
            })

response = agent.invoke(
    input={
        'messages':[
              {'role':'user', 'content':'What is My Name'}
             ]
            }
            )



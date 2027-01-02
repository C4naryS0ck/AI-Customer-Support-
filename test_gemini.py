from dotenv import load_dotenv
from pydantic_ai import Agent

load_dotenv()  # .env se key uthata hai

agent = Agent("google:gemini-3.5-flash-lite")
result = agent.run_sync("Say hello in one line.")
print(result.output)
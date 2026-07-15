from dotenv import load_dotenv
import litellm

load_dotenv()

from src.agents.personal_finance import create_agent

agent = create_agent()

print("💰 Personal Finance Agent")
print("Digite suas transações ou perguntas (Ctrl+C para sair)\n")

while True:
    try:
        user_input = input("Você: ")
        result = agent.run(user_input)
        print(f"Agent: {result}\n")
    except KeyboardInterrupt:
        print("\nAté logo!")
        break
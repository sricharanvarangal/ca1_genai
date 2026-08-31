from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_mistralai import ChatMistralAI

load_dotenv()

SYSTEM_PROMPT = """   """

model = ChatMistralAI(model="mistral-small-latest")
messages = [SystemMessage(content=SYSTEM_PROMPT)]

print("Welcome to GameMatch! Type '0' to exit.")
print("Tell me your platform, favourite games, genres, budget, or mood.")

while True:
    prompt = input("You: ").strip()
    if prompt == "0":
        print("Happy gaming!")
        break
    if not prompt:
        continue

    messages.append(HumanMessage(content=prompt))
    try:
        response = model.invoke(messages)
    except Exception as error:
        print(f"Could not get a recommendation: {error}")
        print("Check that MISTRAL_API_KEY in .env is valid, then try again.")
        messages.pop()
        continue

    messages.append(AIMessage(content=response.content))
    print(f"\nGameMatch: {response.content}\n")

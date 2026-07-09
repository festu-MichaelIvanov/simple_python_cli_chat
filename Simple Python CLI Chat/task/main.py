import os

import dotenv
from openai import OpenAI

dotenv.load_dotenv()

def calculate_cost(prompt_tokens, completion_tokens):
    prompt_cost = (prompt_tokens / 1_000_000) * 0.75
    completion_cost = (completion_tokens / 1_000_000) * 4.5
    return prompt_cost + completion_cost


if __name__ == '__main__':
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
    )
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant for a simple CLI chat. "
                "If the user wants to end the conversation, call the "
                "end_conversation function."
            ),
        }
    ]

    tools = [
        {
            "type": "function",
            "function": {
                "name": "end_conversation",
                "description": "End the conversation when the user requests it.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": [],
                },
            },
        }
    ]

    total_cost = 0

    while True:
        user_message = input("Enter a message: ")
        messages.append(
            {
                "role": "user",
                "content": user_message,
            }
        )
        response = client.chat.completions.create(
            model="gpt-5.4-mini",
            messages=messages,
            tools=tools,
        )
        message = response.choices[0].message
        total_cost += calculate_cost(
            response.usage.prompt_tokens,
            response.usage.completion_tokens,
        )

        if message.tool_calls:
            tool_call = message.tool_calls[0]

            print(tool_call.id)
            print(f"You: {user_message}")
            print("Assistant: None")
            print(f"Cost: ${total_cost:.8f}")
            break

        print(f"You: {user_message}")
        print(f"Assistant: {message.content}")
        print(f"Cost: ${total_cost:.8f}")

        messages.append(
            {
                "role": "assistant",
                "content": message.content,
            }
        )

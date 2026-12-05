import time

# import groq API key
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

start = time.time()
reply = Groq().chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[{"role": "user", "content": "In a short response, what is the most important move in competitive Pokemon?"}],
    reasoning_effort="low",
)
end = time.time()

print(reply.choices[0].message.content)
print(f"({end - start:.1f}s)")
import os
from dotenv import load_dotenv
from groq import Groq
from prompt import SYSTEM_PROMPT, create_prompt

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")

client = Groq(api_key=api_key)

def generate_answer(question, retrieved_chunks):

    context = ""

    for chunk in retrieved_chunks:
        context += (
            f"\nSource: {chunk['source']}"
            f"\nPage: {chunk['page']}"
            f"\nContent: {chunk['text']}\n"
        )

    user_prompt = create_prompt(context, question)

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0
    )

    return response.choices[0].message.content
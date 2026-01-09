# import os
# from dotenv import load_dotenv
# from langchain.agents import initialize_agent, AgentType, Tool
# from langchain_openai import ChatOpenAI
# from langchain.memory import ConversationBufferMemory
# from langchain_community.tools import DuckDuckGoSearchRun
# import tkinter as tk
# from tkinter import scrolledtext

# # Load environment variables
# load_dotenv()

# # Initialize LLM
# llm = ChatOpenAI(
#     model="gpt-3.5-turbo",
#     temperature=0.7,
#     openai_api_key=os.getenv("OPENAI_API_KEY")
# )

# # Initialize search tool
# search = DuckDuckGoSearchRun()

# # Define tools
# tools = [
#     Tool(
#         name="Internet Search",
#         func=search.run,
#         description="Useful for searching current information, news, facts, or anything you don't know. Input should be a search query."
#     )
# ]

# # Initialize memory
# memory = ConversationBufferMemory(
#     memory_key="chat_history",
#     return_messages=True
# )

# # Create agent
# agent = initialize_agent(
#     tools=tools,
#     llm=llm,
#     agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
#     memory=memory,
#     verbose=True,
#     handle_parsing_errors=True
# )

# # GUI Setup
# def send_message():
#     user_input = user_entry.get()
#     if user_input.strip():
#         chat_display.insert(tk.END, f"You: {user_input}\n", "user")
#         user_entry.delete(0, tk.END)
        
#         try:
#             response = agent.run(user_input)
#             chat_display.insert(tk.END, f"Bot: {response}\n\n", "bot")
#         except Exception as e:
#             chat_display.insert(tk.END, f"Bot: Sorry, I encountered an error: {str(e)}\n\n", "error")
        
#         chat_display.see(tk.END)

# # Create GUI
# root = tk.Tk()
# root.title("AI Chatbot with Internet Search")
# root.geometry("600x500")

# # Chat display
# chat_display = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=70, height=25, font=("Arial", 10))
# chat_display.pack(padx=10, pady=10)
# chat_display.tag_config("user", foreground="blue")
# chat_display.tag_config("bot", foreground="green")
# chat_display.tag_config("error", foreground="red")

# # User input
# input_frame = tk.Frame(root)
# input_frame.pack(padx=10, pady=(0, 10), fill=tk.X)

# user_entry = tk.Entry(input_frame, font=("Arial", 12))
# user_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
# user_entry.bind("<Return>", lambda e: send_message())

# send_button = tk.Button(input_frame, text="Send", command=send_message, bg="#4CAF50", fg="white", font=("Arial", 12))
# send_button.pack(side=tk.RIGHT)

# root.mainloop()
import os
import tkinter as tk
from tkinter import scrolledtext
from langchain_community.llms import Ollama
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import Tool
from langchain_core.memory import ConversationBufferMemory
from langchain_core.agents import AgentExecutor, create_react_agent

# Initialize FREE local AI (Ollama)
llm = Ollama(model="llama3.2")

# Initialize FREE internet search
search = DuckDuckGoSearchRun()

# Define tools
tools = [
    Tool(
        name="Internet Search",
        func=search.run,
        description="Search the internet for current information, news, or facts."
    )
]

# Memory for conversations
memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True
)

# Create react agent
agent_core = create_react_agent(llm=llm, tools=tools)

# # Create agent
# agent = initialize_agent(
#     tools=tools,
#     llm=llm,
#     agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
#     memory=memory,
#     verbose=True
# )
agent = AgentExecutor(
    agent=agent_core,
    tools=tools,
    memory=memory,
    verbose=True,
    handle_parsing_errors=True
)

# GUI
def send_message():
    user_input = user_entry.get()
    if user_input.strip():
        chat_display.insert(tk.END, f"You: {user_input}\n", "user")
        user_entry.delete(0, tk.END)
        
        try:
            response = agent.run(user_input)
            chat_display.insert(tk.END, f"Bot: {response}\n\n", "bot")
        except Exception as e:
            chat_display.insert(tk.END, f"Bot: {str(e)}\n\n", "error")
        
        chat_display.see(tk.END)

root = tk.Tk()
root.title("Free AI Chatbot")
root.geometry("600x500")

chat_display = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=70, height=25)
chat_display.pack(padx=10, pady=10)
chat_display.tag_config("user", foreground="blue")
chat_display.tag_config("bot", foreground="green")

input_frame = tk.Frame(root)
input_frame.pack(padx=10, pady=10, fill=tk.X)

user_entry = tk.Entry(input_frame, font=("Arial", 12))
user_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
user_entry.bind("<Return>", lambda e: send_message())

send_button = tk.Button(input_frame, text="Send", command=send_message)
send_button.pack(side=tk.RIGHT)

root.mainloop()

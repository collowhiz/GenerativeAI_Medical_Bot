import tkinter as tk
from tkinter import scrolledtext
import threading

try:
    # from langchain_community.llms import Ollama
    from langchain_ollama import OllamaLLM
    from langchain_community.tools import DuckDuckGoSearchRun
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("Warning: LangChain not installed. Install with: pip install langchain langchain-community")

class FreeChatbot:
    def __init__(self, root):
        self.root = root
        self.root.title("Free AI Chatbot")
        self.root.geometry("700x600")
        
        # Initialize AI
        if OLLAMA_AVAILABLE:
            try:
                self.llm = OllamaLLM(model="tinyllama", base_url="http://localhost:11434")
                self.search = DuckDuckGoSearchRun()
                self.status = "✅ AI Ready"
            except Exception as e:
                self.llm = None
                self.status = f"❌ Error: {str(e)}"
        else:
            self.llm = None
            self.status = "❌ LangChain not installed"
        
        self.setup_ui()
    
    def setup_ui(self):
        # Status label
        status_label = tk.Label(self.root, text=self.status, font=("Arial", 10), fg="green" if "✅" in self.status else "red")
        status_label.pack(pady=5)
        
        # Chat display
        self.chat_display = scrolledtext.ScrolledText(
            self.root, 
            wrap=tk.WORD, 
            width=80, 
            height=30,
            font=("Arial", 10),
            bg="#f0f0f0"
        )
        self.chat_display.pack(padx=10, pady=10)
        
        # Configure tags
        self.chat_display.tag_config("user", foreground="blue", font=("Arial", 10, "bold"))
        self.chat_display.tag_config("bot", foreground="green")
        self.chat_display.tag_config("thinking", foreground="gray", font=("Arial", 9, "italic"))
        
        # Input frame
        input_frame = tk.Frame(self.root)
        input_frame.pack(padx=10, pady=(0, 10), fill=tk.X)
        
        self.user_entry = tk.Entry(input_frame, font=("Arial", 12))
        self.user_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.user_entry.bind("<Return>", lambda e: self.send_message())
        
        self.send_button = tk.Button(
            input_frame, 
            text="Send", 
            command=self.send_message,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 12),
            padx=20
        )
        self.send_button.pack(side=tk.RIGHT)
        
        # Welcome message
        welcome = "Welcome! Ask me anything.\n\n"
        if self.llm:
            welcome += "💡 Try: 'What is machine learning?' or 'Search for current weather in Nairobi'\n\n"
        else:
            welcome += "⚠️ AI not available. Please install Ollama and run: ollama pull llama3.2\n\n"
        
        self.chat_display.insert(tk.END, welcome, "bot")
    
    def send_message(self):
        user_input = self.user_entry.get().strip()
        if not user_input:
            return
        
        # Display user message
        self.chat_display.insert(tk.END, f"You: {user_input}\n", "user")
        self.user_entry.delete(0, tk.END)
        self.send_button.config(state="disabled")
        
        # Show thinking indicator
        self.chat_display.insert(tk.END, "Bot is thinking...\n", "thinking")
        self.chat_display.see(tk.END)
        
        # Process in background thread
        thread = threading.Thread(target=self.get_response, args=(user_input,))
        thread.start()
    
    def get_response(self, user_input):
        try:
            if not self.llm:
                response = "❌ AI not available. Please install Ollama:\n1. Download from https://ollama.com/download\n2. Run: ollama pull llama3.2"
            else:
                # Check if user wants internet search
                search_keywords = ['search', 'current', 'latest', 'news', 'today', 'weather', 'price']
                if any(keyword in user_input.lower() for keyword in search_keywords):
                    search_results = self.search.run(user_input)
                    prompt = f"Based on this information: {search_results}\n\nAnswer the question: {user_input}"
                    response = self.llm.invoke(prompt)
                else:
                    response = self.llm.invoke(user_input)
        
        except Exception as e:
            response = f"❌ Error: {str(e)}\n\nMake sure Ollama is running (check http://localhost:11434)"
        
        # Update UI in main thread
        self.root.after(0, self.display_response, response)
    
    def display_response(self, response):
        # Remove "thinking" message
        content = self.chat_display.get("1.0", tk.END)
        if "Bot is thinking..." in content:
            lines = content.split('\n')
            self.chat_display.delete("1.0", tk.END)
            for line in lines:
                if "Bot is thinking..." not in line:
                    self.chat_display.insert(tk.END, line + '\n')
        
        # Display bot response
        self.chat_display.insert(tk.END, f"Bot: {response}\n\n", "bot")
        self.chat_display.see(tk.END)
        self.send_button.config(state="normal")
        self.user_entry.focus()

if __name__ == "__main__":
    root = tk.Tk()
    app = FreeChatbot(root)
    root.mainloop()
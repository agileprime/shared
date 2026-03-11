import json
import requests

def get_weather(latitude: float, longitude: float):
	"""Fetches live weather data using Open-Meteo API."""
	url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current_weather=true"
	response = requests.get(url)
	if response.status_code == 200:
		data = response.json()
		temp = data["current_weather"]["temperature"]
		wind = data["current_weather"]["windspeed"]
		return f"It is currently {temp}°C with a wind speed of {wind} km/h."
	return "Error: Could not retrieve weather data."

# This is what you would pass to an LLM like Gemini or GPT-4
TOOLS_SCHEMA = [{
	"name": "get_weather",
	"description": "Get the current weather for a specific location using coordinates.",
	"parameters": {
		"type": "object",
		"properties": {
		    "latitude": {"type": "number"},
		    "longitude": {"type": "number"}
		},
		"required": ["latitude", "longitude"]
	}
}]

# Mapping string names to actual functions

tool_map = {
	"get_weather": get_weather
}

class AgentM:

	def __init__(self):
		self.schema = TOOLS_SCHEMA
		self.tool_registry = tool_map
		# 'Memory'
		self.chat_history = [
		    {"role": "system", "content": "You are a helpful assistant with access to tools."}
		]


	def mock_llm_reasoning(self, prompt):
		"""
		In a real app, this is where you call the LLM API.
		The LLM would see the schema and return the JSON below.
		"""
		
		# Simulating the LLM identifying that 'Paris' needs the get_weather tool
		if "paris" in prompt.lower():
		    return {
		        "tool": "get_weather",
		        "args": {"latitude": 48.8566, "longitude": 2.3522}
		    }
		return None

	def add_to_memory(self, role, content, tool_call_id=None):
		"""Appends a new interaction to the history."""
		entry = {"role": role, "content": content}
		if tool_call_id:
			entry["tool_call_id"] = tool_call_id
		self.chat_history.append(entry)

	def run(self, user_input):
		#prev_q = self.chat_history[-1]["content"]
		#print(f"\n[History]: {prev_q}")

		# 1. Record User Input
		prompt = user_input
		print(f"\n[User]: {user_input}")
		self.add_to_memory("user", user_input)

		# 2. Planning (LLM identifies the tool and arguments)
		decision = self.mock_llm_reasoning(prompt)
		print(f"[*] AgentM is processing prompt: '{prompt}'")
		
		if decision:
			tool_name = decision["tool"]
			args = decision["args"]

		# 3. Planning Phase (Simulated LLM logic)
		# The agent looks at memory to see if it already knows the answer
		if "weather" in user_input.lower() and "Paris" in user_input:
			plan = {"action": "call_tool", "tool": "get_weather", "args": args}
		elif "wait" in user_input.lower() or "remember" in user_input.lower():
			plan = {"action": "search_memory"}
		else:
			plan = {"action": "chat"}

#		if not decision:
#		    return "I'm not sure how to help with that."

		# 4. Execution Phase
		if plan["action"] == "call_tool":
			result = self.tool_registry[plan["tool"]](**plan["args"])
			# Save the TOOL output to memory
			#self.add_to_memory("tool", result, tool_call_id="call_123")
			response = f"I checked the weather: {result}"
		
		elif plan["action"] == "search_memory":
			# Accessing the second to last item (the previous user question)
			prev_q = self.chat_history[-2]["content"] if len(self.chat_history) > 1 else "nothing"
			response = f"You previously asked: '{prev_q}'"
		
		else:
			response = "I'm here to help!"

		# 5. Final Agent Response
		#self.add_to_memory("assistant", response)
		print(f"[AgentM]: {response}")

# --- Test Drive ---
agent = AgentM()

# Turn 1: Ask a question that requires a tool
agent.run("What is the weather in Paris?")

# Turn 2: Ask a follow-up that requires memory
agent.run("Wait, what did I just ask you?")

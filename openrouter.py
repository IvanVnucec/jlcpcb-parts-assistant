import json
import urllib.request

class ToolException(Exception):
    pass

class OpenRouterAgent:
    def __init__(self, key, model, instructions="", tools=None):
        self.key = key
        self.model = model
        self.instructions = instructions
        self.messages = [{"role": "system", "content": self.instructions}]
        self.tools = tools
        self.tool_schemas = [tool["schema"] for tool in self.tools.values()] if self.tools else None

    def _get_api_stream(self):
        req = urllib.request.Request(
            url="https://openrouter.ai/api/v1/chat/completions",
            data=json.dumps({
                "model": self.model,
                "messages": self.messages,
                "tools": self.tool_schemas,
                "stream": True
            }).encode("utf-8"),
            headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
            method="POST"
        )
        resp = urllib.request.urlopen(req)
        assert resp.getcode() == 200
        def generator():
            buffer = b""
            while True:
                chunk = resp.read(16)
                if not chunk:
                    break
                buffer += chunk
                while b"\n" in buffer:
                    line_bytes, buffer = buffer.split(b"\n", 1)
                    line = line_bytes.decode("utf-8")
                    if not line:
                        continue
                    if line.startswith("data: "):
                        data = line[6:]
                        if data == "[DONE]":
                            return
                        try:
                            yield json.loads(data)
                        except:
                            continue
        return generator()

    def get_response(self, content):
        self.messages.append({"role": "user", "content": content})
        while True:
            is_final = True
            accumulated_message = {"role": "assistant", "content": "", "tool_calls": []}
            for chunk in self._get_api_stream():
                if "choices" in chunk and chunk["choices"]:
                    delta = chunk["choices"][0]["delta"]
                    if "tool_calls" in delta:
                        is_final = False
                        tool_calls = delta["tool_calls"]
                        for tool_call in tool_calls:
                            idx = tool_call["index"]
                            while len(accumulated_message["tool_calls"]) <= idx:
                                accumulated_message["tool_calls"].append({"id": None, "type": "function", "function": {"name": None, "arguments": ""}})
                            if "id" in tool_call and tool_call["id"]:
                                accumulated_message["tool_calls"][idx]["id"] = tool_call["id"]
                            tool_function = tool_call["function"]
                            if "name" in tool_function and tool_function["name"]:
                                accumulated_message["tool_calls"][idx]["function"]["name"] = tool_function["name"]
                            if "arguments" in tool_function and tool_function["arguments"]:
                                accumulated_message["tool_calls"][idx]["function"]["arguments"] += tool_function["arguments"]
                    if "reasoning" in delta and delta["reasoning"]:
                        yield {'type': 'reasoning', 'content': delta['reasoning']}
                    if "content" in delta and delta["content"]:
                        accumulated_message["content"] += delta["content"]
                        yield {'type': 'final', 'content': delta['content']}
            self.messages.append(accumulated_message)
            if is_final:
                return
            for tool_call in accumulated_message["tool_calls"]:
                name = tool_call["function"]["name"]
                try:
                    args = json.loads(tool_call["function"]["arguments"] or "{}")
                    yield {"type": "tool_call", "name": name, "arguments": args}
                    result = self.tools[name]["function"](**args)
                    yield {'type': 'tool_result', 'name': name, 'result': result}
                except json.JSONDecodeError as e:
                    result = f"ERROR. Malformed function arguments: {e}"
                    yield {'type': 'tool_error', 'name': name, 'result': result}
                except (ToolException, TypeError) as e:
                    result = f"ERROR: {e}"
                    yield {'type': 'tool_error', 'name': name, 'result': result}
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "name": name,
                    "content": json.dumps(result)
                })

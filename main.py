#!/usr/bin/env python3
"""
Terminal AI chat tool using the OpenAI Chat Completions API.
Set OPENAI_API_KEY in the environment and run this script.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Dict, List

try:
    import requests
except ImportError:
    requests = None

API_URL = "https://api.openai.com/v1/chat/completions"
MODEL = "gpt-3.5-turbo"
SYSTEM_PROMPT = "You are a helpful terminal chat assistant."


def get_api_key() -> str:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        print("ERROR: OPENAI_API_KEY must be set.", file=sys.stderr)
        sys.exit(1)
    return key


def send_chat(messages: List[Dict[str, str]]) -> str:
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 1000,
    }
    headers = {
        "Authorization": f"Bearer {get_api_key()}",
        "Content-Type": "application/json",
    }

    if requests:
        try:
            response = requests.post(API_URL, json=payload, headers=headers, timeout=120)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as exc:
            print("Request failed:", exc, file=sys.stderr)
            sys.exit(1)
    else:
        encoded = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(API_URL, data=encoded, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            print(f"Request failed: {exc.code}\n{body}", file=sys.stderr)
            sys.exit(1)
        except urllib.error.URLError as exc:
            print("Request failed:", exc.reason, file=sys.stderr)
            sys.exit(1)

    if not data or "choices" not in data or not data["choices"]:
        print("Invalid response from API.", file=sys.stderr)
        sys.exit(1)

    content = data["choices"][0].get("message", {}).get("content", "")
    return content.strip()


def print_help() -> None:
    print("Commands:")
    print("  /help   Show this help message")
    print("  /reset  Reset conversation history")
    print("  /exit   Exit the chat")
    print("")


def main() -> None:
    conversation: List[Dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]

    print("AI terminal chat. Type /help for commands.")
    print("Press Ctrl+D or type /exit to quit.")

    while True:
        try:
            prompt = input("You: ").strip()
        except EOFError:
            print("\nExiting.")
            break

        if not prompt:
            continue

        if prompt.lower() == "/help":
            print_help()
            continue

        if prompt.lower() == "/reset":
            conversation = [{"role": "system", "content": SYSTEM_PROMPT}]
            print("Conversation reset.")
            continue

        if prompt.lower() == "/exit":
            print("Goodbye.")
            break

        conversation.append({"role": "user", "content": prompt})
        print("AI: thinking...")
        response = send_chat(conversation)
        conversation.append({"role": "assistant", "content": response})
        print(f"AI: {response}\n")


if __name__ == "__main__":
    main()

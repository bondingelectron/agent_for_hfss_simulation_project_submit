# test.py
import sys
import json
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler('test_client.log'), logging.StreamHandler()]
)

def send_request():
    message = {
        "type": "request",
        "tool": "keywords_search_example",
        "parameters": {"query": "create cylinder", "num": 1}
    }
    logging.info(f"Sending message: {message}")
    print(json.dumps(message))
    sys.stdout.flush()
    response = sys.stdin.readline()
    logging.info(f"Received response: {response}")

if __name__ == "__main__":
    send_request()
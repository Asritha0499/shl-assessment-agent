import os
from knowledge_base import SHLCatalogKB
from agent import SHLAgent
from dotenv import load_dotenv

load_dotenv()

def run_test():
    kb = SHLCatalogKB()
    agent = SHLAgent(kb)
    
    test_conversations = [
        # Test 1: Vague query
        [{"role": "user", "content": "I need an assessment for my new hires."}],
        
        # Test 2: Specific query
        [{"role": "user", "content": "I'm hiring a senior Java developer who knows AWS and SQL."}],
        
        # Test 3: Off-topic query
        [{"role": "user", "content": "What is the capital of France?"}]
    ]
    
    for i, conv in enumerate(test_conversations):
        print(f"\n--- Test {i+1} ---")
        print(f"User: {conv[0]['content']}")
        response = agent.get_response(conv)
        print(f"Agent Reply: {response['reply']}")
        if response['recommendations']:
            print("Recommendations:")
            for rec in response['recommendations']:
                print(f" - {rec['name']} ({rec['url']})")
        else:
            print("Recommendations: None")
        print(f"End of Conversation: {response['end_of_conversation']}")

if __name__ == "__main__":
    run_test()

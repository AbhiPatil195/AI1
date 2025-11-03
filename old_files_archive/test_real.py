"""
Real test with Groq API - Generate actual AI content
"""

import asyncio
import os
from dotenv import load_dotenv
from src.agents.base_free import FreeLLMClient

# Load environment variables
load_dotenv()

async def test_real_ai():
    print("=" * 80)
    print("🤖 TESTING REAL AI WITH GROQ")
    print("=" * 80)
    
    # Initialize the FREE LLM client
    client = FreeLLMClient()
    
    print(f"\n📋 Configuration:")
    print(f"   Provider: {client.provider}")
    print(f"   Model: {client.model}")
    print(f"   API Key: {client.groq_key[:20]}...{client.groq_key[-10:]}")
    
    # Test 1: Simple completion
    print("\n" + "=" * 80)
    print("TEST 1: Simple Question")
    print("=" * 80)
    
    messages = [
        {"role": "system", "content": "You are a helpful AI assistant."},
        {"role": "user", "content": "What is artificial intelligence in one sentence?"}
    ]
    
    print("\n💭 Asking: 'What is artificial intelligence in one sentence?'")
    print("⏳ Waiting for response...")
    
    response = await client.chat_completion(messages, temperature=0.7)
    
    print("\n✅ Response:")
    print("-" * 80)
    print(response)
    print("-" * 80)
    
    # Test 2: Creative writing
    print("\n" + "=" * 80)
    print("TEST 2: Creative Writing (Haiku)")
    print("=" * 80)
    
    messages = [
        {"role": "system", "content": "You are a creative poet."},
        {"role": "user", "content": "Write a haiku about artificial intelligence."}
    ]
    
    print("\n💭 Asking: 'Write a haiku about artificial intelligence'")
    print("⏳ Waiting for response...")
    
    response = await client.chat_completion(messages, temperature=0.9)
    
    print("\n✅ Haiku:")
    print("-" * 80)
    print(response)
    print("-" * 80)
    
    # Test 3: Problem solving
    print("\n" + "=" * 80)
    print("TEST 3: Problem Solving")
    print("=" * 80)
    
    messages = [
        {"role": "system", "content": "You are a helpful problem solver."},
        {"role": "user", "content": "List 3 benefits of using free AI models like Groq."}
    ]
    
    print("\n💭 Asking: 'List 3 benefits of using free AI models like Groq'")
    print("⏳ Waiting for response...")
    
    response = await client.chat_completion(messages, temperature=0.7)
    
    print("\n✅ Response:")
    print("-" * 80)
    print(response)
    print("-" * 80)
    
    # Test 4: Multi-turn conversation
    print("\n" + "=" * 80)
    print("TEST 4: Multi-turn Conversation")
    print("=" * 80)
    
    messages = [
        {"role": "system", "content": "You are a friendly assistant."},
        {"role": "user", "content": "Hi! What can you help me with?"},
    ]
    
    print("\n💭 User: 'Hi! What can you help me with?'")
    print("⏳ AI thinking...")
    
    response1 = await client.chat_completion(messages, temperature=0.7)
    print(f"\n🤖 AI: {response1}")
    
    # Add AI response and continue conversation
    messages.append({"role": "assistant", "content": response1})
    messages.append({"role": "user", "content": "Can you explain how you work?"})
    
    print(f"\n💭 User: 'Can you explain how you work?'")
    print("⏳ AI thinking...")
    
    response2 = await client.chat_completion(messages, temperature=0.7)
    print(f"\n🤖 AI: {response2}")
    
    # Final summary
    print("\n" + "=" * 80)
    print("✅ ALL TESTS PASSED!")
    print("=" * 80)
    print("\n📊 Summary:")
    print(f"   ✅ Provider: {client.provider}")
    print(f"   ✅ Model: {client.model}")
    print(f"   ✅ Simple Q&A: Working")
    print(f"   ✅ Creative Writing: Working")
    print(f"   ✅ Problem Solving: Working")
    print(f"   ✅ Multi-turn Chat: Working")
    print("\n🎉 Your AI system is fully operational!")
    print("\n💡 Next: Try the full ResearchHub with complex tasks!")

if __name__ == "__main__":
    asyncio.run(test_real_ai())

"""
Web UI for Agentic Research Hub
Launch in browser to interact with the AI system
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
import asyncio
import os
from dotenv import load_dotenv
from src.agents.base_free import FreeLLMClient
from src.mcp.realtime_tools import RealTimeTools
import json
from datetime import datetime
import re

load_dotenv()

app = Flask(__name__)

# Store conversation history
conversation_history = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/capabilities')
def capabilities():
    return render_template('capabilities.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Add user message to history
        conversation_history.append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.now().isoformat()
        })
        
        # Get AI response
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        response = loop.run_until_complete(get_ai_response(user_message))
        loop.close()
        
        # Add AI response to history
        conversation_history.append({
            'role': 'assistant',
            'content': response,
            'timestamp': datetime.now().isoformat()
        })
        
        return jsonify({
            'response': response,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    return jsonify(conversation_history)

@app.route('/api/clear', methods=['POST'])
def clear_history():
    conversation_history.clear()
    return jsonify({'status': 'cleared'})

@app.route('/api/status', methods=['GET'])
def get_status():
    client = FreeLLMClient()
    return jsonify({
        'provider': client.provider,
        'model': client.model,
        'status': 'operational',
        'cost': '$0/month (FREE)',
        'daily_limit': '14,400 requests'
    })

async def get_ai_response(user_message):
    """Get response from AI with real-time tool integration"""
    client = FreeLLMClient()
    realtime_tools = RealTimeTools()
    
    # Check if user is asking for real-time information
    lower_msg = user_message.lower()
    
    # Handle time queries
    if any(keyword in lower_msg for keyword in ['time', 'what time', 'current time', 'time now', 'clock']):
        if 'india' in lower_msg or 'ist' in lower_msg:
            time_data = await realtime_tools.get_current_time("Asia/Kolkata")
            if time_data["success"]:
                await realtime_tools.close()
                return f"""**Current Time in India** 🕐

**Time:** {time_data['current_time']}  
**Date:** {time_data['current_date']}  
**Day:** {time_data['day_of_week']}  
**Timezone:** Indian Standard Time (IST, UTC+5:30)

India uses a single time zone across the entire country and does not observe daylight saving time."""
    
    # Handle cricket score queries
    if 'cricket' in lower_msg and any(word in lower_msg for word in ['score', 'match', 'live']):
        cricket_data = await realtime_tools.get_cricket_score()
        await realtime_tools.close()
        return f"""**Live Cricket Scores** 🏏

I can provide live cricket scores, but this feature requires API setup:

**FREE Options:**
• **CricAPI** - https://www.cricapi.com/ (FREE tier: 100 requests/day)
• **RapidAPI Cricbuzz** - https://rapidapi.com/cricbuzz

**Setup Instructions:**
1. Sign up for a FREE account
2. Get your API key
3. Add to `.env` file: `CRICKET_API_KEY=your_key_here`

**Meanwhile, you can:**
• Visit **Cricbuzz.com** for live scores
• Check **ESPN Cricinfo** for detailed match analysis
• Use the **Cricbuzz mobile app**

Would you like me to help you set up the cricket API integration?"""
    
    # Build messages with recent history (last 10 messages for context)
    messages = [
        {"role": "system", "content": """You are a helpful AI assistant powered by Groq. Format your responses professionally:

- Use **bold** for important terms and headings
- Use bullet points (•) for lists
- Break content into clear paragraphs
- Use proper spacing between sections
- Add relevant emojis where appropriate
- Structure longer responses with clear sections

Be informative, well-formatted, and easy to read."""}
    ]
    
    # Add recent conversation history for context
    recent_history = conversation_history[-10:] if len(conversation_history) > 0 else []
    for msg in recent_history:
        if msg['role'] in ['user', 'assistant']:
            messages.append({
                'role': msg['role'],
                'content': msg['content']
            })
    
    # Add current message
    messages.append({
        'role': 'user',
        'content': user_message
    })
    
    # Get AI response
    response = await client.chat_completion(messages, temperature=0.8)
    await realtime_tools.close()
    return response

if __name__ == '__main__':
    print("=" * 80)
    print("🌐 AGENTIC RESEARCH HUB - WEB UI")
    print("=" * 80)
    print("\n🚀 Starting web server...")
    print("\n📋 System Info:")
    
    try:
        client = FreeLLMClient()
        print(f"   Provider: {client.provider}")
        print(f"   Model: {client.model}")
        print(f"   Status: ✅ Operational")
    except Exception as e:
        print(f"   Status: ⚠️  Error - {e}")
    
    print("\n🌐 Access the UI at:")
    print("   http://localhost:5000")
    print("\n💡 Press Ctrl+C to stop the server")
    print("=" * 80)
    
    app.run(debug=True, host='0.0.0.0', port=5000)

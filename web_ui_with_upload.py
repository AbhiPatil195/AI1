"""
Web UI with File Upload Support
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask.json.provider import DefaultJSONProvider
import asyncio
import os
from dotenv import load_dotenv
from src.agents.base_free import FreeLLMClient
from src.mcp.realtime_tools import RealTimeTools
from src.mcp.tool_executor import ToolExecutor
from src.memory.provenance import ProvenanceStore
import json
from datetime import datetime
from pathlib import Path
from werkzeug.utils import secure_filename
import math
import pandas as pd

load_dotenv()

class NaNSafeJSONProvider(DefaultJSONProvider):
    """Custom JSON provider that converts NaN to null"""
    def default(self, obj):
        if isinstance(obj, float):
            if math.isnan(obj) or math.isinf(obj):
                return None
        return super().default(obj)
    
    def dumps(self, obj, **kwargs):
        """Override dumps to sanitize data before serialization"""
        return super().dumps(self._sanitize(obj), **kwargs)
    
    def _sanitize(self, obj):
        """Recursively sanitize data to remove NaN values"""
        if isinstance(obj, dict):
            return {k: self._sanitize(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._sanitize(item) for item in obj]
        elif isinstance(obj, float):
            if math.isnan(obj) or math.isinf(obj):
                return None
            return obj
        return obj

app = Flask(__name__)
app.json = NaNSafeJSONProvider(app)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)

# Store conversation history
conversation_history = []

# Initialize tool executor
provenance = ProvenanceStore("./data/provenance")
tool_executor = ToolExecutor(provenance)

ALLOWED_EXTENSIONS = {'txt', 'csv', 'json', 'xlsx', 'xls'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def sanitize_for_json(data):
    """Sanitize data to ensure it's JSON-safe (no NaN, Inf, etc.)"""
    if isinstance(data, dict):
        return {k: sanitize_for_json(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [sanitize_for_json(item) for item in data]
    elif isinstance(data, float):
        if math.isnan(data) or math.isinf(data):
            return None
        return data
    return data

@app.route('/')
def index():
    return render_template('index_upload.html')

@app.route('/capabilities')
def capabilities():
    return render_template('capabilities.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Read file content preview
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            tool_executor.execute("files.read", {"path": filepath})
        )
        loop.close()
        
        if result.success:
            preview = ""
            if result.data['type'] == 'csv':
                preview = f"CSV file with {result.data['rows']} rows and columns: {', '.join(result.data['columns'])}"
            elif result.data['type'] == 'json':
                preview = f"JSON file loaded successfully"
            else:
                preview = f"Text file with {result.data.get('lines', 0)} lines"
            
            return jsonify({
                'success': True,
                'filename': filename,
                'path': filepath,
                'preview': preview,
                'data': sanitize_for_json(result.data)
            })
        else:
            return jsonify({'error': result.error}), 400
    
    return jsonify({'error': 'File type not allowed'}), 400

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        uploaded_file = data.get('uploaded_file')
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Add context about uploaded file if present
        if uploaded_file:
            user_message = f"[File uploaded: {uploaded_file['filename']}]\n{user_message}"
        
        # Add user message to history
        conversation_history.append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.now().isoformat()
        })
        
        # Get AI response
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        response = loop.run_until_complete(get_ai_response(user_message, uploaded_file))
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
        'daily_limit': '14,400 requests',
        'tools': ['files', 'visualization', 'web_scraping', 'time', 'wikipedia']
    })

@app.route('/output/<path:filename>')
def serve_output(filename):
    """Serve generated files"""
    return send_from_directory('output', filename)

async def get_ai_response(user_message, uploaded_file=None):
    """Get response from AI with tool integration"""
    client = FreeLLMClient()
    realtime_tools = RealTimeTools()
    
    # Check if user is asking for real-time information
    lower_msg = user_message.lower()
    
    # Handle time queries
    if any(keyword in lower_msg for keyword in ['time', 'what time', 'current time']):
        if 'india' in lower_msg or 'ist' in lower_msg:
            time_data = await realtime_tools.get_current_time("Asia/Kolkata")
            if time_data["success"]:
                await realtime_tools.close()
                return f"""**Current Time in India** 🕐

**Time:** {time_data['current_time']}  
**Date:** {time_data['current_date']}  
**Day:** {time_data['day_of_week']}  
**Timezone:** Indian Standard Time (IST, UTC+5:30)"""
    
    # Handle visualization requests with uploaded file
    if uploaded_file and any(word in lower_msg for word in ['chart', 'graph', 'plot', 'visualize', 'histogram', 'distribution']):
        file_path = uploaded_file.get('path')
        if file_path:
            # Read the file data
            result = await tool_executor.execute("files.read", {"path": file_path})
            if result.success and result.data['type'] == 'csv':
                # Detect chart type from user message
                chart_type = 'bar'  # Default
                if 'line chart' in lower_msg or 'line graph' in lower_msg or 'trend' in lower_msg:
                    chart_type = 'line'
                elif 'pie chart' in lower_msg or 'pie graph' in lower_msg:
                    chart_type = 'pie'
                elif 'scatter' in lower_msg or 'correlation' in lower_msg:
                    chart_type = 'scatter'
                elif 'bar chart' in lower_msg or 'bar graph' in lower_msg:
                    chart_type = 'bar'
                
                # Detect which column to visualize
                columns = result.data['columns']
                target_column = None
                
                # Check for specific column mentions
                for col in columns:
                    if col.lower() in lower_msg:
                        target_column = col
                        break
                
                # For histogram requests, count occurrences in the target column
                if 'histogram' in lower_msg or 'distribution' in lower_msg:
                    if target_column:
                        # Count occurrences of each value in the column
                        df = pd.read_csv(file_path)
                        
                        if target_column in df.columns:
                            # Get value counts
                            value_counts = df[target_column].value_counts().sort_index()
                            
                            # Create data dictionary with proper labels
                            data = {}
                            for value, count in value_counts.items():
                                if pd.notna(value):  # Skip NaN values
                                    # Create descriptive label
                                    if target_column.lower() == 'survived':
                                        label = 'Survived' if value == 1 else 'Did Not Survive'
                                    else:
                                        label = str(value)
                                    data[label] = int(count)
                            
                            viz_result = await tool_executor.execute("viz.plot", {
                                "data": data,
                                "type": chart_type,
                                "title": f"Distribution of {target_column}",
                                "xlabel": target_column,
                                "ylabel": "Count",
                                "output": f"output/histogram_{target_column}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                            })
                            
                            if viz_result.success:
                                await realtime_tools.close()
                                total = sum(data.values())
                                breakdown = "\n".join([f"   • {k}: {v} ({v/total*100:.1f}%)" for k, v in data.items()])
                                return f"""**Histogram Created!** 📊

I've created a histogram showing the distribution of **{target_column}**.

**File:** {uploaded_file['filename']}  
**Column:** {target_column}  
**Total count:** {total}

**Distribution:**
{breakdown}

**Chart saved to:** `{viz_result.data['path']}`

You can view the image in the output folder!"""
                
                # Handle PIE CHART requests
                elif chart_type == 'pie' and target_column:
                    df = pd.read_csv(file_path)
                    if target_column in df.columns:
                        value_counts = df[target_column].value_counts()
                        data = {}
                        for value, count in value_counts.items():
                            if pd.notna(value):
                                if target_column.lower() == 'survived':
                                    label = 'Survived' if value == 1 else 'Did Not Survive'
                                else:
                                    label = str(value)
                                data[label] = int(count)
                        
                        viz_result = await tool_executor.execute("viz.plot", {
                            "data": data,
                            "type": "pie",
                            "title": f"{target_column} Distribution",
                            "output": f"output/pie_{target_column}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                        })
                        
                        if viz_result.success:
                            await realtime_tools.close()
                            total = sum(data.values())
                            breakdown = "\n".join([f"   • {k}: {v} ({v/total*100:.1f}%)" for k, v in data.items()])
                            return f"""**Pie Chart Created!** 🥧

I've created a pie chart showing the distribution of **{target_column}**.

**File:** {uploaded_file['filename']}  
**Column:** {target_column}  
**Total:** {total}

**Breakdown:**
{breakdown}

**Chart saved to:** `{viz_result.data['path']}`

You can view the image in the output folder!"""
                
                # Handle SCATTER PLOT requests (needs 2 columns)
                elif chart_type == 'scatter':
                    # Try to find two numeric columns mentioned in the message
                    df = pd.read_csv(file_path)
                    detected_columns = [col for col in columns if col.lower() in lower_msg]
                    
                    if len(detected_columns) >= 2:
                        col_x, col_y = detected_columns[0], detected_columns[1]
                    else:
                        # Default to first two numeric columns
                        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
                        if len(numeric_cols) >= 2:
                            col_x, col_y = numeric_cols[0], numeric_cols[1]
                        else:
                            await realtime_tools.close()
                            return f"""**Cannot Create Scatter Plot** ❌

Scatter plots require at least 2 numeric columns.

**Available columns:** {', '.join(columns)}

Try mentioning two columns, e.g., "scatter plot of Age vs Fare" """
                    
                    # Extract data for scatter plot
                    x_data = df[col_x].dropna().tolist()
                    y_data = df[col_y].dropna().tolist()
                    
                    # Ensure both lists are same length
                    min_len = min(len(x_data), len(y_data))
                    x_data = x_data[:min_len]
                    y_data = y_data[:min_len]
                    
                    viz_result = await tool_executor.execute("viz.plot", {
                        "data": {"x": x_data, "y": y_data},
                        "type": "scatter",
                        "title": f"{col_x} vs {col_y}",
                        "xlabel": col_x,
                        "ylabel": col_y,
                        "output": f"output/scatter_{col_x}_{col_y}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    })
                    
                    if viz_result.success:
                        await realtime_tools.close()
                        return f"""**Scatter Plot Created!** 🔵

I've created a scatter plot showing the relationship between **{col_x}** and **{col_y}**.

**File:** {uploaded_file['filename']}  
**X-axis:** {col_x}  
**Y-axis:** {col_y}  
**Data points:** {len(x_data)}

**Chart saved to:** `{viz_result.data['path']}`

Use this to identify correlations or patterns between the two variables!"""
                
                # Handle LINE CHART requests
                elif chart_type == 'line' and target_column:
                    df = pd.read_csv(file_path)
                    if target_column in df.columns:
                        # For line charts, use index or first column as x-axis
                        y_data = df[target_column].dropna()
                        
                        # Create x-axis (could be index or another column)
                        if len(columns) >= 2 and columns[0] != target_column:
                            x_col = columns[0]
                            x_data = df[x_col].iloc[:len(y_data)].tolist()
                            x_label = x_col
                        else:
                            x_data = list(range(len(y_data)))
                            x_label = "Index"
                        
                        # Create data dict
                        data = {str(x): float(y) for x, y in zip(x_data, y_data) if pd.notna(y)}
                        
                        viz_result = await tool_executor.execute("viz.plot", {
                            "data": data,
                            "type": "line",
                            "title": f"{target_column} Over {x_label}",
                            "xlabel": x_label,
                            "ylabel": target_column,
                            "output": f"output/line_{target_column}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                        })
                        
                        if viz_result.success:
                            await realtime_tools.close()
                            return f"""**Line Chart Created!** 📈

I've created a line chart showing **{target_column}** over {x_label}.

**File:** {uploaded_file['filename']}  
**Column:** {target_column}  
**Data points:** {len(data)}

**Chart saved to:** `{viz_result.data['path']}`

Great for identifying trends and patterns!"""
                
                # Fallback: Use first two columns for simple charts
                df_data = result.data.get('preview', [])
                if df_data and len(df_data) > 0:
                    if len(columns) >= 2:
                        # Filter out NaN values and convert to safe types
                        data = {}
                        for row in df_data:
                            key = row[columns[0]]
                            value = row[columns[1]]
                            # Skip if key or value is None/NaN
                            if key is not None and value is not None:
                                # Convert to float if possible, otherwise skip
                                try:
                                    value_float = float(value)
                                    if not (math.isnan(value_float) or math.isinf(value_float)):
                                        data[str(key)] = value_float
                                except (ValueError, TypeError):
                                    # If conversion fails, skip this row
                                    pass
                        
                        viz_result = await tool_executor.execute("viz.plot", {
                            "data": data,
                            "type": chart_type,
                            "title": f"Chart from {uploaded_file['filename']}",
                            "output": f"output/chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                        })
                        
                        if viz_result.success:
                            await realtime_tools.close()
                            return f"""**Chart Created!** 📊

I've created a {chart_type} chart from your uploaded file.

**File:** {uploaded_file['filename']}  
**Chart saved to:** {viz_result.data['path']}

The chart shows data from columns: {columns[0]} vs {columns[1]}

You can find the image in the output folder!"""
    
    # Build messages
    system_content = """You are a helpful AI assistant powered by Groq. Format your responses professionally:

- Use **bold** for important terms and headings
- Use bullet points (•) for lists
- Break content into clear paragraphs
- Use proper spacing between sections
- Add relevant emojis where appropriate

You have access to these tools:
- File operations (read/write/list files)
- Data visualization (create charts)
- Web scraping
- Real-time data (time, Wikipedia)

If the user asks you to create a chart or analyze data, let them know they can upload a file or provide data inline."""

    if uploaded_file:
        system_content += f"\n\nUser has uploaded a file: {uploaded_file['filename']}. Data preview: {uploaded_file.get('preview', 'File loaded')}"
    
    messages = [{"role": "system", "content": system_content}]
    
    # Add recent conversation history
    recent_history = conversation_history[-10:] if len(conversation_history) > 0 else []
    for msg in recent_history:
        if msg['role'] in ['user', 'assistant']:
            messages.append({
                'role': msg['role'],
                'content': msg['content']
            })
    
    # Add current message
    messages.append({'role': 'user', 'content': user_message})
    
    # Get AI response
    response = await client.chat_completion(messages, temperature=0.8)
    await realtime_tools.close()
    return response

if __name__ == '__main__':
    print("=" * 80)
    print("🌐 AGENTIC RESEARCH HUB - WEB UI WITH FILE UPLOAD")
    print("=" * 80)
    print("\n🚀 Starting web server...")
    print("\n📋 System Info:")
    
    try:
        client = FreeLLMClient()
        print(f"   Provider: {client.provider}")
        print(f"   Model: {client.model}")
        print(f"   Status: ✅ Operational")
        print(f"   Features: File Upload, Visualization, Web Scraping")
    except Exception as e:
        print(f"   Status: ⚠️  Error - {e}")
    
    print("\n🌐 Access the UI at:")
    print("   http://localhost:5001")
    print("\n💡 Press Ctrl+C to stop the server")
    print("=" * 80)
    
    app.run(debug=True, host='0.0.0.0', port=5001)

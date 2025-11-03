# NaN JSON Serialization Fix - Summary

## Issue Description
**Error:** `❌ Network error: Unexpected token 'N', ..." "Age": NaN, "... is not valid JSON`

This error occurred when the web UI attempted to send JSON responses containing `NaN` (Not a Number) values. JSON specification doesn't support `NaN`, `Infinity`, or `-Infinity` values - they must be converted to `null` or filtered out.

## Root Cause
The issue originated from multiple sources:

1. **CSV/Excel Data Processing**: When reading CSV or Excel files with pandas, missing or invalid numeric values become `NaN`
2. **Data Serialization**: Python's `NaN` values from pandas DataFrames were being passed directly to JSON responses
3. **Visualization Data**: When extracting data for charts, `NaN` values weren't being filtered out before creating visualizations

## Files Modified

### 1. `web_ui_with_upload.py`

#### Change 1: Enhanced NaNSafeJSONProvider
```python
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
```

**Purpose**: Recursively sanitizes all data structures before JSON serialization, converting NaN/Inf to null.

#### Change 2: Added sanitize_for_json Helper Function
```python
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
```

**Purpose**: Standalone function for explicit data sanitization before sending responses.

#### Change 3: Applied Sanitization to Upload Endpoint
```python
return jsonify({
    'success': True,
    'filename': filename,
    'path': filepath,
    'preview': preview,
    'data': sanitize_for_json(result.data)  # ← Added sanitization
})
```

**Purpose**: Ensures uploaded file data is sanitized before sending to client.

#### Change 4: Enhanced Visualization Data Extraction
```python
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
```

**Purpose**: Filters out NaN values when preparing data for charts, preventing them from reaching JSON serialization.

## How the Fix Works

### Layer 1: Data Source (tool_executor.py - Already Present)
- Pandas DataFrames are cleaned using `df.where(pd.notnull(df), None)` when reading files
- This converts pandas NaN to Python None

### Layer 2: Data Processing (web_ui_with_upload.py - NEW)
- Explicit filtering when extracting data for visualizations
- Converts NaN/None to valid values or skips invalid data

### Layer 3: JSON Serialization (web_ui_with_upload.py - ENHANCED)
- Custom JSON provider intercepts all jsonify() calls
- Recursively sanitizes data structures
- Converts any remaining NaN/Inf to null

## Testing the Fix

### Test Case 1: Upload CSV with Missing Values
```csv
Name,Age,Score
Alice,25,85
Bob,NaN,90
Charlie,30,NaN
```

**Expected Result**: File uploads successfully, NaN values converted to null in JSON response.

### Test Case 2: Create Visualization with Missing Data
**Action**: Upload CSV with NaN values and request "create a bar chart"

**Expected Result**: Chart created with only valid data points, NaN values filtered out.

### Test Case 3: API Response Check
**Action**: Check browser DevTools → Network tab → Response

**Expected Result**: All JSON responses are valid, no NaN values present.

## Verification Steps

1. **Start the Web Server**:
   ```bash
   python web_ui_with_upload.py
   ```

2. **Test File Upload**:
   - Upload a CSV file with missing values
   - Check browser console for errors
   - Verify file info displays correctly

3. **Test Visualization**:
   - Upload a CSV with NaN values
   - Request "create a chart"
   - Verify chart generates without errors

4. **Check Network Tab**:
   - Open browser DevTools → Network
   - Perform actions
   - Verify all JSON responses are valid

## Additional Notes

### Why Three Layers?
- **Defense in Depth**: Multiple safeguards ensure NaN values never reach the client
- **Performance**: Early filtering (Layer 1) prevents unnecessary processing
- **Robustness**: Final sanitization (Layer 3) catches any edge cases

### Alternative Approaches Considered
1. **Client-side handling**: Would require JavaScript to parse invalid JSON (not possible)
2. **String replacement**: Would corrupt valid data containing "NaN" in text
3. **Pandas-only solution**: Doesn't catch NaN values introduced by other operations

## Related Files
- `src/mcp/tool_executor.py`: Already has NaN handling for pandas DataFrames
- `web_ui.py`: Doesn't handle file uploads, so NaN less likely but could add same protections
- `templates/index_upload.html`: Frontend error handling improved to show better messages

## Status
✅ **RESOLVED** - All NaN serialization issues fixed across three defensive layers.

## Date Fixed
October 31, 2025

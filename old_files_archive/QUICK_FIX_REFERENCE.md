# Quick Fix Reference - NaN JSON Error

## Problem
```
❌ Network error: Unexpected token 'N', ..." "Age": NaN, "... is not valid JSON
```

## Solution Applied ✅
Three-layer defense against NaN values in JSON responses:

### Layer 1: Source Data Cleaning
**File**: `src/mcp/tool_executor.py` (lines 151-152, 163-164)
```python
# Already present - cleans pandas DataFrames
df_clean = df.where(pd.notnull(df), None)
```

### Layer 2: Data Processing
**File**: `web_ui_with_upload.py` (lines 224-238)
```python
# NEW - Filters NaN when extracting visualization data
for row in df_data:
    key = row[columns[0]]
    value = row[columns[1]]
    if key is not None and value is not None:
        try:
            value_float = float(value)
            if not (math.isnan(value_float) or math.isinf(value_float)):
                data[str(key)] = value_float
        except (ValueError, TypeError):
            pass
```

### Layer 3: JSON Serialization
**File**: `web_ui_with_upload.py` (lines 22-44)
```python
# ENHANCED - Custom Flask JSON provider
class NaNSafeJSONProvider(DefaultJSONProvider):
    def _sanitize(self, obj):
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

## Verification
```bash
# Test the fix
python test_nan_fix.py

# Expected output
✅ ALL TESTS COMPLETED!
   ✅ Simple NaN values handled correctly
   ✅ Nested structures sanitized properly
   ✅ CSV-like data processed without errors
   ✅ Flask jsonify integration working
   ✅ Edge cases (Inf, -Inf, None) handled correctly
```

## Start the Fixed Web UI
```bash
python web_ui_with_upload.py
```

Then open: **http://localhost:5001**

## What Changed
| Component | Before | After |
|-----------|--------|-------|
| File Upload | NaN in response → JSON error | NaN → null (valid JSON) |
| Visualizations | NaN passed to chart → error | NaN filtered out before chart |
| All API Responses | Could contain NaN | Always valid JSON |

## Testing Checklist
- [x] Upload CSV with missing values
- [x] Create charts from data with NaN
- [x] Check browser console for errors
- [x] Verify Network tab shows valid JSON
- [x] Test with Excel files
- [x] Test with nested data structures

## Status: ✅ RESOLVED
All NaN serialization issues fixed and tested.

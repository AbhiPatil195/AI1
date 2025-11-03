"""
Quick test to verify uploaded file
"""
import pandas as pd

# Read the uploaded file
df = pd.read_csv('uploads/titanic.csv')

print("=" * 60)
print("✅ FILE UPLOAD SUCCESSFUL!")
print("=" * 60)
print(f"\n📁 File: titanic.csv")
print(f"📊 Rows: {len(df)}")
print(f"📋 Columns: {len(df.columns)}")
print(f"\nColumn names: {', '.join(df.columns.tolist())}")
print(f"\n🎯 First 5 rows:")
print(df.head())
print("\n" + "=" * 60)
print("Your file uploaded perfectly! Try asking:")
print("'Create a bar chart from this data'")
print("=" * 60)

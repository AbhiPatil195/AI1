"""
Create charts from the uploaded Titanic data
"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Read data
df = pd.read_csv('uploads/titanic.csv')

# Create output directory
Path('output').mkdir(exist_ok=True)

print("=" * 60)
print("📊 CREATING TITANIC CHARTS")
print("=" * 60)

# Chart 1: Survival Count
print("\n1. Creating survival chart...")
survival_counts = df['Survived'].value_counts()
plt.figure(figsize=(8, 6))
plt.bar(['Died', 'Survived'], survival_counts.values, color=['#ff6b6b', '#51cf66'])
plt.title('Titanic Survival Count', fontsize=16, fontweight='bold')
plt.ylabel('Number of Passengers')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('output/titanic_survival.png', dpi=150)
print("✅ Saved: output/titanic_survival.png")
plt.close()

# Chart 2: Survival by Class
print("\n2. Creating survival by class chart...")
class_survival = df.groupby('Pclass')['Survived'].value_counts().unstack()
plt.figure(figsize=(10, 6))
class_survival.plot(kind='bar', color=['#ff6b6b', '#51cf66'])
plt.title('Titanic Survival by Passenger Class', fontsize=16, fontweight='bold')
plt.xlabel('Passenger Class (1=First, 2=Second, 3=Third)')
plt.ylabel('Number of Passengers')
plt.legend(['Died', 'Survived'])
plt.xticks(rotation=0)
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('output/titanic_class_survival.png', dpi=150)
print("✅ Saved: output/titanic_class_survival.png")
plt.close()

# Chart 3: Gender Survival
print("\n3. Creating gender survival chart...")
gender_survival = df.groupby('Sex')['Survived'].value_counts().unstack()
plt.figure(figsize=(8, 6))
gender_survival.plot(kind='bar', color=['#ff6b6b', '#51cf66'])
plt.title('Titanic Survival by Gender', fontsize=16, fontweight='bold')
plt.xlabel('Gender')
plt.ylabel('Number of Passengers')
plt.legend(['Died', 'Survived'])
plt.xticks(rotation=0)
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('output/titanic_gender_survival.png', dpi=150)
print("✅ Saved: output/titanic_gender_survival.png")
plt.close()

# Chart 4: Age Distribution
print("\n4. Creating age distribution chart...")
plt.figure(figsize=(10, 6))
plt.hist(df['Age'].dropna(), bins=30, color='#4c6ef5', edgecolor='black', alpha=0.7)
plt.title('Titanic Passenger Age Distribution', fontsize=16, fontweight='bold')
plt.xlabel('Age')
plt.ylabel('Number of Passengers')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('output/titanic_age_distribution.png', dpi=150)
print("✅ Saved: output/titanic_age_distribution.png")
plt.close()

print("\n" + "=" * 60)
print("✅ ALL CHARTS CREATED!")
print("=" * 60)
print("\n📁 Check the 'output' folder for:")
print("   - titanic_survival.png")
print("   - titanic_class_survival.png")
print("   - titanic_gender_survival.png")
print("   - titanic_age_distribution.png")
print("\n🎉 Your Titanic data visualizations are ready!")

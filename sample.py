"""
Simple Sample - Works with Raw Excel Files
No data preparation needed!
"""

import pandas as pd
from matcher import find_top_matches

print("NANNY MATCHING - SIMPLE USAGE")

print("\nLoading data...")
parents = pd.read_excel('data/Parent_data.xlsx')
nannies = pd.read_excel('data/Nanny_data.xlsx')

print(f"✓ Loaded {len(parents)} parents")
print(f"✓ Loaded {len(nannies)} nannies")

# Pick first parent
parent = parents.iloc[0]

# Get info
parent_name = parent.get('Invitee Name', 'Unknown')
if pd.notna(parent_name):
    parent_name = str(parent_name).split()[0]  # First name only

print(f"\nMatching for: {parent_name}")
print(f"  Location: {parent.get('Parent Location', 'Unknown')}")
print(f"  Baby Age: {parent.get('Baby Age', 'Unknown')}")

# Find matches
print(f"\nFinding top 3 matches...")
top_matches = find_top_matches(parent, nannies, top_n=3)

# Display results
print("TOP 3 MATCHES")

for rank, (idx, nanny) in enumerate(top_matches.iterrows(), 1):
    print(f"\n🏆 Rank {rank}: {nanny['Full Name']}")
    print(f"   Score: {nanny['Total Score']:.1f}/100")
    print(f"   Location: {nanny['Location']}")
    print(f"   Working Hours: {nanny['Working Hours']}")

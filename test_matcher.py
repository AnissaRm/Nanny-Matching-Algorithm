"""
Test script to verify matcher.py works correctly
"""

import pandas as pd
from matcher import find_top_matches, score_single_match

print("TESTING MATCHER.PY")

# Test 1: Check if functions import correctly
print("\n✓ Test 1: All functions imported successfully")

# Test 2: Create sample data
print("\n✓ Test 2: Creating sample parent and nanny data...")

# Sample parent
parent_data = {
    'Parent Location': 'whitefield',
    'Type of Nanny': 'Full time Nanny (6 to 10 hours)',
    "Baby's Age": '8 months',
    'Preferred Language': 'kannada, english'
}
parent = pd.Series(parent_data)

# Sample nannies
nanny_data = pd.DataFrame({
    'Nanny ID': ['N001', 'N002', 'N003'],
    'Full Name': ['Manjula', 'Sujatha', 'Renuka'],
    'Home Location': ['whitefield', 'shivaji nagar', 'whitefield'],
    'Willing to Travel (km)': [True, True, False],
    'Working Hours': [8.0, 6.0, 9.0],
    'Experience (Years)': [10, 5, 3],
    'Languages': ['kannada, tamil', 'kannada, hindi', 'kannada, english']
})

print("  Sample parent: Whitefield, Full time, 8 months baby, Kannada+English")
print("  Sample nannies: 3 test nannies")

# Test 3: Score a single match
print("\n✓ Test 3: Testing score_single_match function...")
test_nanny = nanny_data.iloc[0]
scores = score_single_match(parent, test_nanny)
print(f"  Manjula vs Parent: {scores['total_score']:.1f}/100")
print(f"    Location: {scores['location_score']:.1f}/30")
print(f"    Hours: {scores['hours_score']:.1f}/20")
print(f"    Age: {scores['age_score']:.1f}/15")
print(f"    Language: {scores['language_score']:.1f}/10")

# Test 4: Find top matches
print("\n✓ Test 4: Testing find_top_matches function...")
top_matches = find_top_matches(parent, nanny_data, top_n=3)
print(f"  Found {len(top_matches)} matches")
print("\n  Top 3 Matches:")
for idx, nanny in top_matches.iterrows():
    print(f"    {nanny['Full Name']:15} - Score: {nanny['Total Score']:.1f} ({nanny['Home Location']})")

# Test 5: Verify scoring logic
print("\n✓ Test 5: Verifying scoring logic...")
expected_total = (scores['location_score'] + scores['budget_score'] + 
                 scores['hours_score'] + scores['age_score'] + scores['language_score'])
actual_total = scores['total_score']

if abs(expected_total - actual_total) < 0.01:
    print(f"  ✅ Score calculation correct: {actual_total:.2f} = sum of components")
else:
    print(f"  ❌ Score calculation error: {actual_total:.2f} != {expected_total:.2f}")


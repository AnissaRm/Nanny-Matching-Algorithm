"""
Urban Parent Company - Nanny Matching Algorithm
Passionett AI Automation Sprint - Anissa Rmedi

Usage:
    import pandas as pd
    from matcher import find_top_matches
    
    parents = pd.read_excel('Parent_data.xlsx')
    nannies = pd.read_excel('Nanny_data.xlsx')
    
    parent = parents.iloc[0]
    top_matches = find_top_matches(parent, nannies, top_n=3)
"""

import pandas as pd
import numpy as np
import re

# DATA CONVERSION FUNCTIONS

def convert_baby_age_to_months(age_str):
    """Convert baby age strings into integer months"""
    if pd.isna(age_str):
        return None
    
    age_str = str(age_str).lower().strip()
    
    if 'month' in age_str:
        try:
            return int(age_str.split()[0])
        except:
            return None
    
    if 'year' in age_str:
        try:
            years = float(age_str.split()[0])
            return int(years * 12)
        except:
            return None
    
    return None


def convert_hours_to_weekly(hours_str, type_of_nanny=None):
    """Convert various hour formats to hours per week"""
    if pd.isna(hours_str) and pd.isna(type_of_nanny):
        return None
    
    # Handle parent's "Type of Nanny" field
    if pd.notna(type_of_nanny):
        type_str = str(type_of_nanny).lower()
        if '24 hours' in type_str or 'live-in' in type_str:
            return 168
        elif 'full time' in type_str:
            return 56
        elif 'part time' in type_str:
            return 28
    
    # Handle nanny's "Working Hours" field
    if pd.notna(hours_str) and hours_str != 'Not Specified':
        hours_str = str(hours_str).lower().strip()
        
        if '24' in hours_str or 'live' in hours_str:
            return 168
        
        numbers = re.findall(r'\d+', hours_str)
        if numbers:
            daily_hours = int(numbers[0])
            return daily_hours * 7
    
    return None


def extract_languages(lang_str):
    """Extract and normalize languages from a string into a set"""
    if pd.isna(lang_str):
        return set()
    
    languages = str(lang_str).lower().split(',')
    return {lang.strip() for lang in languages if lang.strip()}


# SCORING FUNCTIONS

def score_location(parent_location, nanny_location, willing_to_travel):
    """Score location match (0-30 points, weight 30%)"""
    if pd.isna(parent_location) or pd.isna(nanny_location):
        return 0
    
    parent_loc = str(parent_location).lower().strip()
    nanny_loc = str(nanny_location).lower().strip()
    
    if parent_loc == nanny_loc:
        return 30
    
    if willing_to_travel == True:
        return 18
    
    return 0


def score_budget(parent_budget, nanny_rate):
    """Score budget/rate match (0-25 points, weight 25%)"""
    return 15  # Default placeholder since budget data not available


def score_hours(parent_hours_needed, nanny_hours_available):
    """Score hours match (0-20 points, weight 20%)"""
    if pd.isna(parent_hours_needed):
        return 8
    
    if pd.isna(nanny_hours_available):
        return 8
    
    parent_hours = float(parent_hours_needed)
    nanny_hours = float(nanny_hours_available)
    
    if nanny_hours >= parent_hours:
        return 20
    
    ratio = nanny_hours / parent_hours
    
    if ratio >= 0.80:
        return 14
    else:
        return 4


def score_baby_age(baby_age_months, nanny_experience_years):
    """Score age match (0-15 points, weight 15%)"""
    if pd.isna(baby_age_months):
        return 0
    
    if pd.isna(nanny_experience_years):
        return 11.25
    
    exp_years = float(nanny_experience_years)
    
    if exp_years >= 10:
        return 15
    elif exp_years >= 5:
        return 13.5
    elif exp_years >= 2:
        return 12
    elif exp_years >= 0:
        return 9
    else:
        return 11.25


def score_languages(parent_languages, nanny_languages):
    """Score language match (0-10 points, weight 10%)"""
    if not parent_languages:
        return 5
    
    if not nanny_languages:
        return 3
    
    matching_languages = parent_languages & nanny_languages
    
    if not matching_languages:
        return 0
    
    match_percentage = len(matching_languages) / len(parent_languages)
    
    return match_percentage * 10


# MAIN MATCHING FUNCTIONS


def score_single_match(parent_row, nanny_row):
    """
    Calculate total match score for one parent-nanny pair
    Works with raw Excel data - handles different column names automatically
    """
    # Extract parent data (handle both column name variations)
    parent_location = parent_row['Parent Location']
    parent_hours = convert_hours_to_weekly(None, parent_row['Type of Nanny'])
    baby_age = convert_baby_age_to_months(parent_row["Baby's Age"])
    
    # Handle parent language column (might be 'Language' or 'Preferred Language')
    if 'Preferred Language' in parent_row.index:
        parent_langs = extract_languages(parent_row['Preferred Language'])
    elif 'Language' in parent_row.index:
        parent_langs = extract_languages(parent_row['Language'])
    else:
        parent_langs = set()
    
    # Extract nanny data (handle both column name variations)
    # IMPORTANT: Raw Excel has 'Parent Location' for nannies (confusing name!)
    if 'Home Location' in nanny_row.index:
        nanny_location = nanny_row['Home Location']
    elif 'Parent Location' in nanny_row.index:
        nanny_location = nanny_row['Parent Location']
    else:
        nanny_location = None
    
    willing_travel = nanny_row.get('Willing to Travel (km)', False)
    
    # Handle working hours
    if 'Working Hours' in nanny_row.index:
        nanny_hours = convert_hours_to_weekly(nanny_row['Working Hours'], None)
    else:
        nanny_hours = None
    
    nanny_experience = nanny_row.get('Experience (Years)', None)
    nanny_langs = extract_languages(nanny_row.get('Languages', ''))
    
    # Calculate individual scores
    location_score = score_location(parent_location, nanny_location, willing_travel)
    budget_score = score_budget(None, None)
    hours_score = score_hours(parent_hours, nanny_hours)
    age_score = score_baby_age(baby_age, nanny_experience)
    language_score = score_languages(parent_langs, nanny_langs)
    
    # Total score (out of 100)
    total = location_score + budget_score + hours_score + age_score + language_score
    
    return {
        'total_score': round(total, 2),
        'location_score': round(location_score, 2),
        'budget_score': round(budget_score, 2),
        'hours_score': round(hours_score, 2),
        'age_score': round(age_score, 2),
        'language_score': round(language_score, 2)
    }


def find_top_matches(parent_row, nanny_dataframe, top_n=3):
    """
    Find top N nanny matches for a given parent
    Works with raw Excel data - no preprocessing needed!
    
    Args:
        parent_row: Single row from parent DataFrame
        nanny_dataframe: Full DataFrame of available nannies
        top_n: Number of top matches to return (default 3)
    
    Returns:
        DataFrame with top N matches sorted by score
    """
    matches = []
    
    # Detect which location column exists in nanny data
    if 'Home Location' in nanny_dataframe.columns:
        location_col = 'Home Location'
    elif 'Parent Location' in nanny_dataframe.columns:
        location_col = 'Parent Location'
    else:
        raise ValueError("Nanny data must have either 'Home Location' or 'Parent Location' column")
    
    # Score every nanny against this parent
    for idx, nanny_row in nanny_dataframe.iterrows():
        # Skip nannies with missing critical data
        if pd.isna(nanny_row[location_col]):
            continue
        
        # Calculate match score
        scores = score_single_match(parent_row, nanny_row)
        
        # Get working hours for display
        working_hours = nanny_row.get('Working Hours', 'Not Specified')
        if pd.isna(working_hours):
            working_hours = 'Not Specified'
        
        # Store result
        match_data = {
            'Nanny ID': nanny_row.get('Nanny ID', idx),
            'Full Name': nanny_row.get('Full Name', 'Unknown'),
            'Location': nanny_row[location_col],
            'Working Hours': working_hours,
            'Total Score': scores['total_score'],
            'Location Score': scores['location_score'],
            'Budget Score': scores['budget_score'],
            'Hours Score': scores['hours_score'],
            'Age Score': scores['age_score'],
            'Language Score': scores['language_score']
        }
        matches.append(match_data)
    
    # Convert to DataFrame and sort by total score
    matches_df = pd.DataFrame(matches)
    
    if len(matches_df) == 0:
        return pd.DataFrame()  # Return empty DataFrame if no matches
    
    matches_df = matches_df.sort_values('Total Score', ascending=False)
    
    # Return top N matches
    return matches_df.head(top_n)

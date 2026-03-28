"""
Ordinal variable mapping for survey questions.
Converts multi-level ordinal variables into simplified 2-3 level categories
to make accuracy and off-by-one metrics more meaningful.
"""

from typing import Dict, List, Any, Tuple
import pandas as pd

# Mapping of variable names to their ordinal simplification rules
# Format: variable_id -> {original_value: simplified_value}
ORDINAL_SIMPLIFICATIONS = {
    # Employment Level
    "E140": {
        1: 1,  # Entry level -> Non-management
        2: 1,  # Experienced -> Non-management
        3: 2,  # Manager -> Management
        4: 2,  # Executive -> Management
    },
    
    # Education Level (PPEDUC5: 1=No HS, 2=HS, 3=Some college, 4=Bachelor's, 5=Master's+)
    "PPEDUC5": {
        1: 1,  # No HS -> HS or less
        2: 1,  # HS grad -> HS or less
        3: 2,  # Some college -> Some college
        4: 3,  # Bachelor's -> Bachelor's+
        5: 3,  # Master's+ -> Bachelor's+
    },
    
    # Education Level (PPEDUCAT: similar to PPEDUC5)
    "PPEDUCAT": {
        1: 1,  # No HS -> HS or less
        2: 1,  # HS grad -> HS or less
        3: 2,  # Some college -> Some college
        4: 3,  # Bachelor's -> Bachelor's+
        5: 3,  # Master's+ -> Bachelor's+
    },
    
    # Family Income (PPINC7: 1=<10k, 2=10-25k, 3=25-50k, 4=50-75k, 5=75-100k, 6=100-150k, 7=>150k)
    "PPINC7": {
        1: 1,  # <$10k -> Low (<$50k)
        2: 1,  # $10-25k -> Low
        3: 1,  # $25-50k -> Low
        4: 2,  # $50-75k -> Middle ($50-100k)
        5: 2,  # $75-100k -> Middle
        6: 3,  # $100-150k -> High (>$100k)
        7: 3,  # >$150k -> High
    },
    
    # Party ID (partyid7: 1=Strong Rep, 2=Weak Rep, 3=Lean Rep, 4=Ind, 5=Lean Dem, 6=Weak Dem, 7=Strong Dem)
    "partyid7": {
        1: 1,  # Strong Rep -> Republican
        2: 1,  # Weak Rep -> Republican
        3: 1,  # Lean Rep -> Republican
        4: 3,  # Independent -> Independent
        5: 2,  # Lean Dem -> Democrat
        6: 2,  # Weak Dem -> Democrat
        7: 2,  # Strong Dem -> Democrat
    },
    
    # Political Ideology (ppp10012: 1=Extremely Liberal ... 7=Extremely Conservative)
    "ppp10012": {
        1: 1,  # Extremely Liberal -> Liberal
        2: 1,  # Liberal -> Liberal
        3: 2,  # Slightly Liberal -> Moderate
        4: 2,  # Moderate -> Moderate
        5: 2,  # Slightly Conservative -> Moderate
        6: 3,  # Conservative -> Conservative
        7: 3,  # Extremely Conservative -> Conservative
    },
    
    # Attention to Politics (ppm22229 / XPPM22229: 1=Very, 2=Fairly, 3=Not very, 4=Not at all)
    "ppm22229": {
        1: 1,  # Very -> Closely following
        2: 1,  # Fairly -> Closely following
        3: 2,  # Not very -> Not closely
        4: 2,  # Not at all -> Not closely
    },
    "XPPM22229": {
        1: 1,  # Very -> Closely following
        2: 1,  # Fairly -> Closely following
        3: 2,  # Not very -> Not closely
        4: 2,  # Not at all -> Not closely
    },
    
    # Interest in Politics (ppp10035: 1=Very, 2=Somewhat, 3=Slightly, 4=Not at all)
    "ppp10035": {
        1: 1,  # Very -> Interested
        2: 1,  # Somewhat -> Interested
        3: 2,  # Slightly -> Not interested
        4: 2,  # Not at all -> Not interested
    },
    
    # Concern about Personal Information (ppc21505: 1=Not at all, 2=Slightly, 3=Somewhat, 4=Very)
    "ppc21505": {
        1: 2,  # Not at all -> Not concerned
        2: 2,  # Slightly -> Not concerned
        3: 1,  # Somewhat -> Concerned
        4: 1,  # Very -> Concerned
    },
    
    # Social Media Usage (ppc21607: 1=Do not agree, 2=Somewhat agree, 3=Agree, 4=Strongly agree)
    "ppc21607": {
        1: 2,  # Do not agree -> Disagree
        2: 1,  # Somewhat agree -> Agree
        3: 1,  # Agree -> Agree
        4: 1,  # Strongly agree -> Agree
    },
    
    # Credit Score Self-rating (ppfs1482: 1=Very poor, 2=Poor, 3=Fair, 4=Good, 5=Excellent)
    "ppfs1482": {
        1: 2,  # Very poor -> Poor/Fair
        2: 2,  # Poor -> Poor/Fair
        3: 2,  # Fair -> Poor/Fair
        4: 1,  # Good -> Good/Excellent
        5: 1,  # Excellent -> Good/Excellent
    },
    
    # Total Household Assets (ppfsasset: 1=<25k ... 8=>2M)
    "ppfsasset": {
        1: 1,  # <$25k -> Low (<$100k)
        2: 1,  # $25-50k -> Low
        3: 1,  # $50-100k -> Low
        4: 2,  # $100-250k -> Medium ($100-500k)
        5: 2,  # $250-500k -> Medium
        6: 3,  # $500k-1M -> High (>$500k)
        7: 3,  # $1-2M -> High
        8: 3,  # >$2M -> High
    },
    
    # Overall Health Status (pph10001: 1=Excellent, 2=Very good, 3=Good, 4=Fair, 5=Poor)
    "pph10001": {
        1: 1,  # Excellent -> Healthy
        2: 1,  # Very good -> Healthy
        3: 1,  # Good -> Healthy
        4: 2,  # Fair -> Not healthy
        5: 2,  # Poor -> Not healthy
    },
    
    # Smoking Frequency (pph10221: 1=Every day, 2=Some days, 3=Not at all)
    "pph10221": {
        1: 1,  # Every day -> Smoker
        2: 1,  # Some days -> Smoker
        3: 2,  # Not at all -> Non-smoker
    },
    
    # Quality of Medical Care (pph20030: 1=Excellent, 2=Very good, 3=Good, 4=Fair, 5=Poor)
    "pph20030": {
        1: 1,  # Excellent -> Satisfied
        2: 1,  # Very good -> Satisfied
        3: 1,  # Good -> Satisfied
        4: 2,  # Fair -> Not satisfied
        5: 2,  # Poor -> Not satisfied
    },
    
    # Health Insurance Satisfaction (pph20031: 1=Very, 2=Moderately, 3=Slightly, 4=Not at all)
    "pph20031": {
        1: 1,  # Very satisfied -> Satisfied
        2: 1,  # Moderately satisfied -> Satisfied
        3: 2,  # Slightly satisfied -> Not satisfied
        4: 2,  # Not satisfied -> Not satisfied
    },
    
    # Vaccine-related attitudes (pph21901-pph21905: agreement scale)
    # 1=Strongly agree, 2=Agree, 3=Somewhat agree, 4=Somewhat disagree, 5=Disagree, 6=Strongly disagree
    "pph21901": {
        1: 1,  # Strongly agree -> Agree
        2: 1,  # Agree -> Agree
        3: 1,  # Somewhat agree -> Agree
        4: 2,  # Somewhat disagree -> Disagree
        5: 2,  # Disagree -> Disagree
        6: 2,  # Strongly disagree -> Disagree
    },
    "pph21902": {
        1: 1,  # Strongly agree -> Agree
        2: 1,  # Agree -> Agree
        3: 1,  # Somewhat agree -> Agree
        4: 2,  # Somewhat disagree -> Disagree
        5: 2,  # Disagree -> Disagree
        6: 2,  # Strongly disagree -> Disagree
    },
    "pph21903": {
        1: 1,  # Strongly agree -> Agree
        2: 1,  # Agree -> Agree
        3: 1,  # Somewhat agree -> Agree
        4: 2,  # Somewhat disagree -> Disagree
        5: 2,  # Disagree -> Disagree
        6: 2,  # Strongly disagree -> Disagree
    },
    "pph21904": {
        1: 1,  # Strongly agree -> Agree
        2: 1,  # Agree -> Agree
        3: 1,  # Somewhat agree -> Agree
        4: 2,  # Somewhat disagree -> Disagree
        5: 2,  # Disagree -> Disagree
        6: 2,  # Strongly disagree -> Disagree
    },
    "pph21905": {
        1: 1,  # Strongly agree -> Agree
        2: 1,  # Agree -> Agree
        3: 1,  # Somewhat agree -> Agree
        4: 2,  # Somewhat disagree -> Disagree
        5: 2,  # Disagree -> Disagree
        6: 2,  # Strongly disagree -> Disagree
    },
    
    # Vaccine Side Effects Frequency (pph21906: 1=Very often, 2=Often, 3=Sometimes, 4=Rarely, 5=Never)
    "pph21906": {
        1: 1,  # Very often -> Frequently
        2: 1,  # Often -> Frequently
        3: 2,  # Sometimes -> Occasionally
        4: 2,  # Rarely -> Occasionally
        5: 3,  # Never -> Never
    },
    
    # Religious Service Attendance (ppp20072: typically 1=>Once/wk, 2=Once/wk, 3=2-3x/month, 4=Once/month, 5=Few times/yr, 6=Never)
    "ppp20072": {
        1: 1,  # More than once/week -> Frequently
        2: 1,  # Once a week -> Frequently
        3: 2,  # 2-3 times per month -> Occasionally
        4: 2,  # Once a month -> Occasionally
        5: 2,  # Few times per year -> Occasionally
        6: 3,  # Never -> Never
    },
}

# Ordinal variables that should use simplified scoring
ORDINAL_VARIABLES = set(ORDINAL_SIMPLIFICATIONS.keys())


def simplify_ordinal_value(variable_id: str, value: int) -> int:
    """
    Convert an original ordinal value to its simplified version.
    
    Args:
        variable_id: Survey variable ID (e.g., 'PPEDUC5')
        value: Original value (int)
        
    Returns:
        Simplified value (int), or original value if variable not in mapping
    """
    # Ensure value is scalar (not pandas Series or ndarray)
    if hasattr(value, 'item'):
        value = value.item()
    
    if variable_id not in ORDINAL_SIMPLIFICATIONS:
        return value
    
    mapping = ORDINAL_SIMPLIFICATIONS[variable_id]
    result = mapping.get(value, value)
    
    # Ensure result is also scalar
    if hasattr(result, 'item'):
        result = result.item()
    
    return result


def simplify_dataframe_values(df: pd.DataFrame, variables: List[str] = None) -> pd.DataFrame:
    """
    Apply ordinal simplification to a DataFrame.
    
    Args:
        df: DataFrame with survey responses
        variables: Specific variables to simplify (if None, simplifies all ordinal variables)
        
    Returns:
        DataFrame with simplified ordinal values
    """
    df_simplified = df.copy()
    
    vars_to_simplify = variables or list(ORDINAL_VARIABLES)
    
    for var in vars_to_simplify:
        if var in df_simplified.columns:
            df_simplified[var] = df_simplified[var].apply(
                lambda x: simplify_ordinal_value(var, int(x)) if pd.notna(x) else x
            )
    
    return df_simplified


def get_ordinal_variables_info() -> Dict[str, Dict[str, Any]]:
    """
    Get detailed information about ordinal variable simplifications.
    
    Returns:
        Dict mapping variable IDs to simplification info
    """
    info = {}
    for var_id, mapping in ORDINAL_SIMPLIFICATIONS.items():
        original_levels = len(set(mapping.keys()))
        simplified_levels = len(set(mapping.values()))
        info[var_id] = {
            "original_levels": original_levels,
            "simplified_levels": simplified_levels,
            "mapping": mapping,
        }
    return info


def print_ordinal_summary():
    """Print a summary of all ordinal variable simplifications."""
    info = get_ordinal_variables_info()
    
    print("Ordinal Variable Simplifications Summary")
    print("=" * 80)
    print(f"Total variables: {len(info)}\n")
    
    for var_id, details in sorted(info.items()):
        print(f"{var_id:20} : {details['original_levels']} -> {details['simplified_levels']} levels")
        print(f"  Mapping: {details['mapping']}")
        print()


def recode_ordinal_variables(df, recoding_dict=None):
    """
    Apply ordinal variable recoding to dataframe.
    
    Creates new columns with suffix '_simplified' for each recoded variable.
    Original columns are preserved.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe with survey response columns
    recoding_dict : dict, optional
        Recoding dictionary. Uses ORDINAL_SIMPLIFICATIONS if not provided.
        
    Returns
    -------
    pd.DataFrame
        Dataframe with new simplified columns added
    dict
        Summary of recoding operations and value distributions
    """
    if recoding_dict is None:
        recoding_dict = ORDINAL_SIMPLIFICATIONS
    
    df_out = df.copy()
    summary = {}
    
    for var, mapping in recoding_dict.items():
        if var not in df.columns:
            continue
            
        col_simplified = f"{var}_simplified"
        
        # Apply mapping
        df_out[col_simplified] = df[var].apply(
            lambda x: mapping.get(int(x), x) if pd.notna(x) and x >= 0 else x
        )
        
        # Store summary
        original_dist = df[var].value_counts().sort_index().to_dict()
        simplified_dist = df_out[col_simplified].value_counts().sort_index().to_dict()
        
        summary[var] = {
            'description': f'{var}: {len(set(mapping.keys()))} -> {len(set(mapping.values()))} levels',
            'original_distribution': original_dist,
            'simplified_distribution': simplified_dist,
            'mapping': mapping
        }
    
    return df_out, summary


def get_ordinal_variables():
    """Return list of all ordinal variables available for recoding."""
    return list(ORDINAL_SIMPLIFICATIONS.keys())


def get_variable_mapping(variable):
    """Get mapping for a specific variable."""
    if variable not in ORDINAL_SIMPLIFICATIONS:
        return None
    return ORDINAL_SIMPLIFICATIONS[variable]


def get_variable_labels(variable):
    """Get labels for simplified levels of a variable."""
    if variable not in ORDINAL_SIMPLIFICATIONS:
        return None
    mapping = ORDINAL_SIMPLIFICATIONS[variable]
    return {v: f"Level {v}" for v in set(mapping.values())}


if __name__ == "__main__":
    print_ordinal_summary()

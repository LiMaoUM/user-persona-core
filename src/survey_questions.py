"""
Survey Questions Dictionary - Generated from variable_info_llm.csv
This file contains all survey questions and their response options for the reasoner module.
"""

# Complete survey questions dictionary
SURVEY_QUESTIONS = {
    "QFLAG": {
        "question": "QFLAG",
        "responses": [
            {"value": 1, "label": "Qualified"},
            {"value": 2, "label": "Terminated"},
            {"value": 3, "label": "Partial"},
            {"value": 4, "label": "Non-responder"}
        ]
    },
    "pph10221": {
        "question": "Q37: Do you NOW smoke cigarettes?",
        "responses": [
            {"value": 1, "label": "Every day"},
            {"value": 2, "label": "Some days"},
            {"value": 3, "label": "Not at all"}
        ]
    },
    "ppsi1916": {
        "question": "Q210: Do you currently use marijuana…?",
        "responses": [
            {"value": 1, "label": "Every day"},
            {"value": 2, "label": "Some days"},
            {"value": 3, "label": "Not at all"}
        ]
    },
    "pph21906": {
        "question": "Q110: How often do you think vaccines have dangerous side effects?",
        "responses": [
            {"value": 1, "label": "Never"},
            {"value": 2, "label": "Rarely"},
            {"value": 3, "label": "Sometimes"},
            {"value": 4, "label": "Often"},
            {"value": 5, "label": "Very often"}
        ]
    },
    "pph21908": {
        "question": "Q130: Overall do you think",
        "responses": [
            {"value": 1, "label": "The benefits of childhood vaccines for measles, mumps and rubella outweigh the risks"},
            {"value": 2, "label": "The risks of childhood vaccines for measles, mumps and rubella outweigh the benefits"}
        ]
    },
    "pph20030": {
        "question": "Q49: Overall, how do you rate the quality of medical care received from your regular doctor in the past 12 months?",
        "responses": [
            {"value": 1, "label": "Excellent"},
            {"value": 2, "label": "Very good"},
            {"value": 3, "label": "Good"},
            {"value": 4, "label": "Fair"},
            {"value": 5, "label": "Poor"},
            {"value": 6, "label": "Have not seen my regular doctor/healthcare provider in the past 12 months"},
            {"value": 7, "label": "Do not have a regular doctor/healthcare provider"}
        ]
    },
    "pph20031": {
        "question": "Q50: Overall, how satisfied are you with your healthcare coverage?",
        "responses": [
            {"value": 1, "label": "Very satisfied"},
            {"value": 2, "label": "Moderately satisfied"},
            {"value": 3, "label": "Slightly satisfied"},
            {"value": 4, "label": "Not satisfied"}
        ]
    },
    "vote2024": {
        "question": "QPID600f: Did you happen to vote in the November 2024 elections for the U.S. President and Congress?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "candidate2024": {
        "question": "QPID600g: Which candidate did you vote for in the 2024 Presidential election?",
        "responses": [
            {"value": 1, "label": "Kamala Harris (Democrat)"},
            {"value": 2, "label": "Donald Trump (Republican)"},
            {"value": 3, "label": "Another candidate, please specify"}
        ]
    },
    "urb_sub_rur": {
        "question": "Urban/Suburban/Rural",
        "responses": [
            {"value": 1, "label": "Urban"},
            {"value": 2, "label": "Rural"},
            {"value": 3, "label": "Suburban"}
        ]
    },
    "ppcm1301": {
        "question": "GOVEMP1: Employer type",
        "responses": [
            {"value": 1, "label": "Government"},
            {"value": 2, "label": "Private-for-profit company"},
            {"value": 3, "label": "Non-profit organization including tax exempt and charitable organizations"},
            {"value": 4, "label": "Self-employed"},
            {"value": 5, "label": "Working in the family business"}
        ]
    },
    "E140": {
        "question": "E140: Which category best describes your level of employment?",
        "responses": [
            {"value": 1, "label": "Entry level"},
            {"value": 2, "label": "Experienced (non-manager)"},
            {"value": 3, "label": "Manager/Supervisor of Staff/Director"},
            {"value": 4, "label": "Executive (SVP, VP, Department Head, President, CFO, etc.)"}
        ]
    },
    "MilVet_1": {
        "question": "DOV: Current Service Member",
        "responses": [
            {"value": 1, "label": "Current Service Member"}
        ]
    },
    "MilVet_2": {
        "question": "DOV: Veteran Service Member",
        "responses": [
            {"value": 1, "label": "Veteran Service Member"}
        ]
    },
    "MilVet_3": {
        "question": "DOV: Non-Military",
        "responses": [
            {"value": 1, "label": "Non-Military"}
        ]
    },
    "pppa1640": {
        "question": "Q254: Have you ever been a member of the Reserve or National Guard?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "pppa1648": {
        "question": "Q26: What is your religion?",
        "responses": [
            {"value": 1, "label": "Catholic"},
            {"value": 2, "label": "Evangelical or Protestant Christian (Baptist, Lutheran, Methodist, Presbyterian, Episcopalian, Pentecostal, Church of Christ, etc.)"},
            {"value": 3, "label": "Jehovah's Witness"},
            {"value": 4, "label": "The Church of Jesus Christ of Latter-day Saints"},
            {"value": 5, "label": "Jewish"},
            {"value": 6, "label": "Islam/Muslim"},
            {"value": 7, "label": "Greek or Russian Orthodox"},
            {"value": 8, "label": "Hindu"},
            {"value": 9, "label": "Buddhist"},
            {"value": 10, "label": "Unitarian (Universalist)"},
            {"value": 11, "label": "Other Christian religion"},
            {"value": 12, "label": "Other non-Christian religion"},
            {"value": 13, "label": "No religion"}
        ]
    },
    "ppp20197": {
        "question": "QEG22: Are you a citizen of the United States?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "votereg_now": {
        "question": "Are you currently registered to vote in the U.S.?",
        "responses": [
            {"value": 1, "label": "Yes, I am registered to vote"},
            {"value": 3, "label": "No, I am not registered to vote"},
            {"value": 4, "label": "Not sure"},
            {"value": 5, "label": "No, I am not eligible to vote"}
        ]
    },
    "ppfs1482": {
        "question": "Q108: Where do you think your credit score falls",
        "responses": [
            {"value": 1, "label": "Very poor"},
            {"value": 2, "label": "Poor"},
            {"value": 3, "label": "Fair"},
            {"value": 4, "label": "Good"},
            {"value": 5, "label": "Excellent"},
            {"value": 6, "label": "Don't know"}
        ]
    },
    "pph10001": {
        "question": "Q1: In general, would you say your health is. . .?",
        "responses": [
            {"value": 1, "label": "Excellent"},
            {"value": 2, "label": "Very good"},
            {"value": 3, "label": "Good"},
            {"value": 4, "label": "Fair"},
            {"value": 5, "label": "Poor"}
        ]
    },
    "pph11301": {
        "question": "Q25_1: Are you a caregiver for one or more children under the age of 18?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "ppp10035": {
        "question": "Q16: In general, how interested are you in politics and public affairs?",
        "responses": [
            {"value": 1, "label": "Very interested"},
            {"value": 2, "label": "Somewhat interested"},
            {"value": 3, "label": "Slightly interested"},
            {"value": 4, "label": "Not at all interested"}
        ]
    },
    "ppcm0160": {
        "question": "Q26: Occupation (detailed) in current or main job",
        "responses": [
            {"value": 1, "label": "Management"},
            {"value": 2, "label": "Business and Financial Operations"},
            {"value": 3, "label": "Computer and Mathematical"},
            {"value": 4, "label": "Architecture and Engineering"},
            {"value": 5, "label": "Life, Physical, and Social Sciences"},
            {"value": 6, "label": "Community and Social Services"},
            {"value": 7, "label": "Legal"},
            {"value": 8, "label": "Teacher, except college and university"},
            {"value": 9, "label": "Teacher, college and university"},
            {"value": 10, "label": "Other professional"},
            {"value": 11, "label": "Medical Doctor (such as physician, surgeon, dentist, veterinarian)"},
            {"value": 12, "label": "Other Health Care Practitioner (such as nurse, pharmacist, chiropractor, dietician)"},
            {"value": 13, "label": "Health Technologist or Technician (such as paramedic, lab technician)"},
            {"value": 14, "label": "Health Care Support (such as nursing aide, orderly, dental assistant)"},
            {"value": 15, "label": "Protective Service (such as firefighter, law enforcement worker)"},
            {"value": 16, "label": "Food Preparation and Serving"},
            {"value": 17, "label": "Building and Grounds Cleaning and Maintenance"},
            {"value": 18, "label": "Personal Care and Service"},
            {"value": 19, "label": "Sales Representative"},
            {"value": 20, "label": "Retail Sales"},
            {"value": 21, "label": "Other Sales"},
            {"value": 22, "label": "Office and Administrative Support"},
            {"value": 23, "label": "Farming, Forestry, and Fishing"},
            {"value": 24, "label": "Construction and Extraction"},
            {"value": 25, "label": "Installation, Maintenance, and Repair"},
            {"value": 26, "label": "Precision Production (such as machinist, welder, baker, printer, tailor)"},
            {"value": 27, "label": "Transportation and Material Moving"},
            {"value": 28, "label": "Armed Services"},
            {"value": 29, "label": "Other (Please specify)"},
            {"value": 30, "label": "Business Operations (including Marketing)"},
            {"value": 31, "label": "Financial Operations or Financial Services (including Financial Advisor, Broker)"},
            {"value": 32, "label": "Education, Training, and Library"},
            {"value": 33, "label": "Arts, Design, Entertainment, Sports, and Media"},
            {"value": 34, "label": "Health Diagnosing or Treating Practitioner (such as physician, nurse, dentist, veterinarian, pharmacist)"},
            {"value": 35, "label": "Sales"}
        ]
    },
    "ppfsasset": {
        "question": "Q22: What is the approximate total amount of your household's savings and investable assets?",
        "responses": [
            {"value": 1, "label": "Under $25,000"},
            {"value": 2, "label": "$25,000 - $49,999"},
            {"value": 3, "label": "$50,000 - $99,999"},
            {"value": 4, "label": "$100,000 - $249,999"},
            {"value": 5, "label": "$250,000 - $499,999"},
            {"value": 6, "label": "$500,000 - $999,999"},
            {"value": 7, "label": "$1,000,000 - $1,999,999"},
            {"value": 8, "label": "$2,000,000 or more"},
            {"value": 9, "label": "Not sure"}
        ]
    },
    "ppc21505": {
        "question": "CU40: How concerned are you about providing personal information over the internet?",
        "responses": [
            {"value": 1, "label": "Not at all concerned"},
            {"value": 2, "label": "Slightly concerned"},
            {"value": 3, "label": "Somewhat concerned"},
            {"value": 4, "label": "Very concerned"}
        ]
    },
    "E104_RET": {
        "question": "E104: Do any of the following currently describe you? ... [Retired]",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "E104_STUD": {
        "question": "E104: Do any of the following currently describe you? ... [A student]",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "E104_STAYHOM": {
        "question": "E104: Do any of the following currently describe you? ... [A stay-at-home spouse or partner]",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "E104_INTERN": {
        "question": "E104: Do any of the following currently describe you? ... [Working in an upaid job, such as an internship or volunteer position]",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "E104_FREELANC": {
        "question": "E104: Do any of the following currently describe you? ... [Working as a freelancer or independent contractor]",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "pph10301": {
        "question": "Q39: And finally, just a couple of questions about alcohol. Which of the following have you had to drink in the past month? [Beer]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Beer (any variety)"}
        ]
    },
    "pph10302": {
        "question": "Q39: And finally, just a couple of questions about alcohol. Which of the following have you had to drink in the past month? [Wine]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Wine (any variety, including port, champagne, etc.)"}
        ]
    },
    "pph10303": {
        "question": "Q39: And finally, just a couple of questions about alcohol. Which of the following have you had to drink in the past month? [Hard liquor]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Hard liquor (any variety, including mixed drinks, cocktails, shots, etc.)"}
        ]
    },
    "pph12242": {
        "question": "Q39: And finally, just a couple of questions about alcohol. Which of the following have you had to drink in the past month? [Malt Beverage or hard seltzer]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Malt Beverage or hard seltzer"}
        ]
    },
    "pph10305": {
        "question": "Q40: Which of the following have you had to drink in the past week? [Beer]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Beer (any variety)"}
        ]
    },
    "pph10306": {
        "question": "Q40: Which of the following have you had to drink in the past week? [Wine]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Wine (any variety, including port, champagne, etc.)"}
        ]
    },
    "pph10307": {
        "question": "Q40: Which of the following have you had to drink in the past week? [Hard liquor]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Hard liquor (any variety, including mixed drinks, cocktails, shots, etc.)"}
        ]
    },
    "pph12243": {
        "question": "Q40: Which of the following have you had to drink in the past week? [Malt Beverage or hard seltzer]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Malt beverage or hard seltzer"}
        ]
    },
    "pph21901": {
        "question": "Q100: How much do you agree with each of the following? [Vaccines protect children from serious diseases]",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "pph21902": {
        "question": "Q100: How much do you agree with each of the following? [Most parents follow recommendations for getting their children vaccinated]",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "pph21903": {
        "question": "Q100: How much do you agree with each of the following? [Parents should be able to decide if their child gets a vaccination or not]",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "pph21904": {
        "question": "Q100: How much do you agree with each of the following? [Parents who skip or delay vaccines for their children are being irresponsible]",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "pph21905": {
        "question": "Q100: How much do you agree with each of the following? [Medical scientists understand the health risks and benefits of childhood vaccines]",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "ppc21607": {
        "question": "CU44: Do you agree or disagree with the following statements?: I use social network sites to communicate with others more than email and instant messenger",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "pph1adhd": {
        "question": "Q19: Have YOU been diagnosed by a doctor or other qualified medical professional with any of the following medical conditions? [ADHD or ADD]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "ADHD or ADD"}
        ]
    },
    "pph1anxi": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Anxiety disorder]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Anxiety disorder"}
        ]
    },
    "pph1bipo": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Bipolar disorder]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Bipolar disorder"}
        ]
    },
    "pph1depr": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Depression]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Depression"}
        ]
    },
    "pph1mood": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Other mood disorders]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Other mood disorder"}
        ]
    },
    "pph1ptsd": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Post-traumatic stress disorder (PTSD)]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Post-traumatic stress disorder (PTSD)"}
        ]
    },
    "pph1scha": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions  [Schizoaffective disorder]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Schizoaffective disorder"}
        ]
    },
    "pph1scph": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Schizophrenia]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Schizophrenia"}
        ]
    },
    "pph1ment": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Other mental health condition not included above]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Other mental health condition not included above"}
        ]
    },
    "pph1nonm": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [None of these]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "None of these"}
        ]
    },
    "ppm22230": {
        "question": "Q9: From which of the following sources do you get political and election news? [Television news programs (morning or evening), television talk shows, public affairs, or news analysis programs ]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Television news programs (morning or evening), television talk shows, public affairs, or news analysis programs"}
        ]
    },
    "ppm22231": {
        "question": "Q9: From which of the following sources do you get political and election news? [Newspapers]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Newspapers"}
        ]
    },
    "ppm22232": {
        "question": "Q9: From which of the following sources do you get political and election news? [Internet sites, chat rooms, or blogs]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Internet sites, chat rooms, or blogs"}
        ]
    },
    "ppm22233": {
        "question": "Q9: From which of the following sources do you get political and election news? [Radio news or talk shows]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Radio news or talk shows"}
        ]
    },
    "ppm22305": {
        "question": "Q9: From which of the following sources do you get political and election news? [Social media]",
        "responses": [
            {"value": 1, "label": "Social media"}
        ]
    },
    "ppm22234": {
        "question": "Q9: From which of the following sources do you get political and election news? [I don't typically access the news]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "I don't typically access the news"}
        ]
    },
    "ppp20072": {
        "question": "Q27: How often do you attend religious services?",
        "responses": [
            {"value": 1, "label": "More than once a week"},
            {"value": 2, "label": "Once a week"},
            {"value": 3, "label": "Once or twice a month"},
            {"value": 4, "label": "A few times a year"},
            {"value": 5, "label": "Once a year or less"},
            {"value": 6, "label": "Never"}
        ]
    },
    "ppp22210": {
        "question": "Q34: Do you or does anyone else you live with currently own any type of gun?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "ppp22211": {
        "question": "Q36: Do you personally own a gun?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "ppm22229": {
        "question": "Q10: How closely do you follow politics on TV, radio, newspapers, or the Internet?",
        "responses": [
            {"value": 1, "label": "Very closely"},
            {"value": 2, "label": "Fairly closely"},
            {"value": 3, "label": "Not very closely"},
            {"value": 4, "label": "Not at all closely"}
        ]
    },
    "vote2020": {
        "question": "Did you happen to vote in the November 2020 elections for the U.S. President and Congress?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "candidate2020": {
        "question": "Which candidate did you vote for in the 2020 Presidential election?",
        "responses": [
            {"value": 1, "label": "Joe Biden (Democrat)"},
            {"value": 2, "label": "Donald Trump (Republican)"},
            {"value": 3, "label": "Another candidate, please specify"}
        ]
    },
    "partyid7": {
        "question": "DERIVED: Political party affiliation (7 categories)",
        "responses": [
            {"value": 1, "label": "Strong Republican"},
            {"value": 2, "label": "Not Strong Republican"},
            {"value": 3, "label": "Leans Republican"},
            {"value": 4, "label": "Undecided/Independent/Other"},
            {"value": 5, "label": "Leans Democrat"},
            {"value": 6, "label": "Not Strong Democrat"},
            {"value": 7, "label": "Strong Democrat"}
        ]
    },
    "ppp10012": {
        "question": "Q11: In general, do you think of yourself as...",
        "responses": [
            {"value": 1, "label": "Extremely liberal"},
            {"value": 2, "label": "Liberal"},
            {"value": 3, "label": "Slightly liberal"},
            {"value": 4, "label": "Moderate, middle of the road"},
            {"value": 5, "label": "Slightly conservative"},
            {"value": 6, "label": "Conservative"},
            {"value": 7, "label": "Extremely conservative"}
        ]
    },
    "PPEDUCAT": {
        "question": "Education (4 Categories)",
        "responses": [
            {"value": 1, "label": "No high school diploma or GED"},
            {"value": 2, "label": "High school graduate (high school diploma or the equivalent GED)"},
            {"value": 3, "label": "Some college or Associate's degree"},
            {"value": 4, "label": "Bachelor's degree or higher"}
        ]
    },
    "PPETHM": {
        "question": "Race / Ethnicity",
        "responses": [
            {"value": 1, "label": "White, Non-Hispanic"},
            {"value": 2, "label": "Black, Non-Hispanic"},
            {"value": 3, "label": "Other, Non-Hispanic"},
            {"value": 4, "label": "Hispanic"},
            {"value": 5, "label": "2+ Races, Non-Hispanic"}
        ]
    },
    "PPGENDER": {
        "question": "Gender",
        "responses": [
            {"value": 1, "label": "Male"},
            {"value": 2, "label": "Female"}
        ]
    },
    "PPREG4": {
        "question": "Region 4 - Based on State of Residence",
        "responses": [
            {"value": 1, "label": "Northeast"},
            {"value": 2, "label": "Midwest"},
            {"value": 3, "label": "South"},
            {"value": 4, "label": "West"}
        ]
    },
    "PPRENT": {
        "question": "Ownership Status of Living Quarters",
        "responses": [
            {"value": 1, "label": "Owned or being bought by you or someone in your household"},
            {"value": 2, "label": "Rented for cash"},
            {"value": 3, "label": "Occupied without payment of cash rent"}
        ]
    },
    "PPMSACAT": {
        "question": "MSA Status",
        "responses": [
            {"value": 0, "label": "Non-Metro"},
            {"value": 1, "label": "Metro"}
        ]
    },
    "PPEDUC5": {
        "question": "Education (5 Categories)",
        "responses": [
            {"value": 1, "label": "No high school diploma or GED"},
            {"value": 2, "label": "High school graduate (high school diploma or the equivalent GED)"},
            {"value": 3, "label": "Some college or Associate's degree"},
            {"value": 4, "label": "Bachelor's degree"},
            {"value": 5, "label": "Master's degree or higher"}
        ]
    },
    "PPINC7": {
        "question": "Household Income",
        "responses": [
            {"value": 1, "label": "Less than $10,000"},
            {"value": 2, "label": "$10,000 to $24,999"},
            {"value": 3, "label": "$25,000 to $49,999"},
            {"value": 4, "label": "$50,000 to $74,999"},
            {"value": 5, "label": "$75,000 to $99,999"},
            {"value": 6, "label": "$100,000 to $149,999"},
            {"value": 7, "label": "$150,000 or more"}
        ]
    },
    "PPMARIT5": {
        "question": "Marital Status",
        "responses": [
            {"value": 1, "label": "Now married"},
            {"value": 2, "label": "Widowed"},
            {"value": 3, "label": "Divorced"},
            {"value": 4, "label": "Separated"},
            {"value": 5, "label": "Never married"}
        ]
    },
    "PPEMPLOY": {
        "question": "Current Employment Status",
        "responses": [
            {"value": 1, "label": "Working full-time"},
            {"value": 2, "label": "Working part-time"},
            {"value": 3, "label": "Not working"}
        ]
    },
    "PPHOUSE4": {
        "question": "Housing Type",
        "responses": [
            {"value": 1, "label": "A one-family house detached from any other house"},
            {"value": 2, "label": "One-family condo or townhouse attached to other units"},
            {"value": 3, "label": "Building with 2 or more apartments"},
            {"value": 4, "label": "Other (mobile home, boat, RV, van, etc.)"}
        ]
    },
    "XPPM22229": {
        "question": "How closely do you follow politics on TV, radio, newspapers, or the internet?",
        "responses": [
            {"value": 1, "label": "Very closely"},
            {"value": 2, "label": "Fairly closely"},
            {"value": 3, "label": "Not very closely"},
            {"value": 4, "label": "Not at all closely"},
            {"value": 5, "label": "Missing"}
        ]
    },
    "XPPHISCAL": {
        "question": "How well or poorly do you…?",
        "responses": [
            {"value": 1, "label": "Low on both domains"},
            {"value": 2, "label": "High on Hispanic domain only"},
            {"value": 3, "label": "High on non-Hispanic domain only"},
            {"value": 4, "label": "High on both domains"},
            {"value": 5, "label": "Missing"},
            {"value": 6, "label": "non-Hispanic"}
        ]
    }
}


def get_question_prompt(question_ids: list = None) -> str:
    """
    Generate a formatted prompt for the LLM with survey questions.
    
    Args:
        question_ids: Optional list of question IDs to include. If None, includes all.
    
    Returns:
        Formatted string with questions and response options
    """
    if question_ids:
        questions = {k: v for k, v in SURVEY_QUESTIONS.items() if k in question_ids}
    else:
        questions = SURVEY_QUESTIONS
    
    prompt = "Please answer the following survey questions based on the persona profile:\n\n"
    
    for var_name, details in questions.items():
        prompt += f"**{details['question']}** (Variable: {var_name})\n"
        for resp in details['responses']:
            prompt += f"  {resp['value']}: {resp['label']}\n"
        prompt += "\n"
    
    return prompt


def get_question_names_by_category():
    """Return question IDs organized by category for easier selection."""
    return {
        # --- Administrative ---
        "admin": [
            "QFLAG"
        ],

        # --- Demographics (Age, Gender, Race, Region, Education, Marital, Housing) ---
        "demographics": [
            "PPGENDER", "PPETHM", "XPPHISCAL",  # Race/Gender/Ethnicity
            "PPEDUCAT", "PPEDUC5",              # Education
            "PPMARIT5",                         # Marital Status
            "PPREG4", "urb_sub_rur", "PPMSACAT",# Geography/Region
            "PPRENT", "PPHOUSE4",               # Housing
            "ppp20197"                          # Citizenship
        ],

        # --- Financial Status (Income, Assets, Credit) ---
        "finances": [
            "PPINC7",       # Income
            "ppfsasset",    # Assets
            "ppfs1482"      # Credit Score Perception
        ],

        # --- Employment ---
        "employment": [
            "PPEMPLOY", "ppcm0160", "ppcm1301", "E140",  # Status, Occupation, Sector, Level
            "E104_RET", "E104_STUD", "E104_STAYHOM", "E104_INTERN", "E104_FREELANC" # Specific Status
        ],

        # --- Military ---
        "military": [
            "MilVet_1", "MilVet_2", "MilVet_3", "pppa1640"
        ],

        # --- Politics & Media Consumption ---
        "politics_media": [
            "partyid7", "ppp10012", "ppp10035",           # Party, Ideology, Interest
            "ppm22229", "XPPM22229",                      # News Attention
            "ppm22230", "ppm22231", "ppm22232", "ppm22233", "ppm22305", "ppm22234" # News Sources
        ],

        # --- Voting History & Intent ---
        "voting": [
            "votereg_now", 
            "vote2024", "candidate2024", 
            "vote2020", "candidate2020"
        ],

        # --- Religion ---
        "religion": [
            "pppa1648", "ppp20072"
        ],

        # --- Health (Physical, Mental, Habits, Insurance) ---
        "health": [
            "pph10001", "pph20030", "pph20031", "pph11301", # General, Doctor, Insurance, Caregiving
            "pph10221", "ppsi1916",                         # Smoking, Marijuana
            "pph1adhd", "pph1anxi", "pph1bipo", "pph1depr", # Mental Health Conditions...
            "pph1mood", "pph1ptsd", "pph1scha", "pph1scph", 
            "pph1ment", "pph1nonm"
        ],

        # --- Vaccine Attitudes ---
        "vaccines": [
            "pph21906", "pph21908", 
            "pph21901", "pph21902", "pph21903", "pph21904", "pph21905"
        ],

        # --- Alcohol Consumption ---
        "alcohol": [
            "pph10301", "pph10302", "pph10303", "pph12242", # Past Month
            "pph10305", "pph10306", "pph10307", "pph12243"  # Past Week
        ],

        # --- Gun Ownership ---
        "guns": [
            "ppp22210", "ppp22211"
        ],

        # --- Technology & Privacy ---
        "technology": [
            "ppc21505", "ppc21607"
        ]
    }

if __name__ == "__main__":
    import json
    
    # Save to JSON file
    with open('data/ipsos_survey_data/survey_questions.json', 'w') as f:
        json.dump(SURVEY_QUESTIONS, f, indent=2)
    
    print(f"Total questions: {len(SURVEY_QUESTIONS)}")
    print("\nQuestion categories:")
    categories = get_question_names_by_category()
    for cat, questions in categories.items():
        print(f"  {cat}: {len(questions)} questions")
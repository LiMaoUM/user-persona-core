"""
Venezuela Survey Questions
Based on CBS News poll (November 2025)
"""

VENEZUELA_QUESTIONS = {
    "venezuela_q1": {
        "question": "Has the Trump administration clearly explained what the U.S. intends to do regarding Venezuela?",
        "options": [
            {"code": 1, "label": "Yes, has explained clearly"},
            {"code": 2, "label": "No, has not explained clearly"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q2": {
        "question": "Does the Trump administration need to explain what the U.S. intends to do regarding Venezuela?",
        "options": [
            {"code": 1, "label": "Yes, needs to explain"},
            {"code": 2, "label": "No, does not need to explain"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q3": {
        "question": "How much of a threat do you think Venezuela is to the United States?",
        "options": [
            {"code": 1, "label": "Major threat"},
            {"code": 2, "label": "Minor threat"},
            {"code": 3, "label": "Not a threat"},
            {"code": 4, "label": "Not sure"}
        ]
    },
    "venezuela_q4": {
        "question": "Would you approve or disapprove of potential U.S. military action in Venezuela?",
        "options": [
            {"code": 1, "label": "Approve"},
            {"code": 2, "label": "Disapprove"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q5": {
        "question": "Should President Trump need congressional approval before taking military action in Venezuela?",
        "options": [
            {"code": 1, "label": "Yes, needs congressional approval"},
            {"code": 2, "label": "No, does not need congressional approval"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q6": {
        "question": "Do you approve or disapprove of the current military attacks on boats suspected of bringing drugs from Venezuela?",
        "options": [
            {"code": 1, "label": "Approve"},
            {"code": 2, "label": "Disapprove"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q7": {
        "question": "Should the administration show evidence that there are drugs on the boats being attacked?",
        "options": [
            {"code": 1, "label": "Yes, should show evidence"},
            {"code": 2, "label": "No, does not need to show evidence"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q8": {
        "question": "Do you think U.S. military action in Venezuela would decrease the amount of drugs coming into the U.S.?",
        "options": [
            {"code": 1, "label": "Yes, would decrease drugs"},
            {"code": 2, "label": "No, would not change amount of drugs"},
            {"code": 3, "label": "Would increase drugs"},
            {"code": 4, "label": "Not sure"}
        ]
    }
}

# Additional context questions from the poll
CONTEXT_QUESTIONS = {
    "economy_q1": {
        "question": "How does Trump describe things with prices and inflation compared to reality?",
        "options": [
            {"code": 1, "label": "Better than they really are"},
            {"code": 2, "label": "About the same as they really are"},
            {"code": 3, "label": "Worse than they really are"},
            {"code": 4, "label": "Not sure"}
        ]
    },
    "economy_q2": {
        "question": "Are prices in general going up or going down?",
        "options": [
            {"code": 1, "label": "Going up"},
            {"code": 2, "label": "Staying about the same"},
            {"code": 3, "label": "Going down"},
            {"code": 4, "label": "Not sure"}
        ]
    },
    "economy_q3": {
        "question": "Are President Trump's policies making the cost of food and groceries go up or down?",
        "options": [
            {"code": 1, "label": "Making costs go up"},
            {"code": 2, "label": "No impact"},
            {"code": 3, "label": "Making costs go down"},
            {"code": 4, "label": "Not sure"}
        ]
    },
    "deportation_q1": {
        "question": "Do you approve or disapprove of the Trump administration's deportation program?",
        "options": [
            {"code": 1, "label": "Approve"},
            {"code": 2, "label": "Disapprove"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "deportation_q2": {
        "question": "Is ICE stopping and detaining the right number of people, more than necessary, or fewer than necessary?",
        "options": [
            {"code": 1, "label": "Right number"},
            {"code": 2, "label": "More than necessary"},
            {"code": 3, "label": "Fewer than necessary"},
            {"code": 4, "label": "Not sure"}
        ]
    },
    "deportation_q3": {
        "question": "Is the deportation program strengthening or undermining the economy?",
        "options": [
            {"code": 1, "label": "Strengthening the economy"},
            {"code": 2, "label": "No impact"},
            {"code": 3, "label": "Undermining the economy"},
            {"code": 4, "label": "Not sure"}
        ]
    }
}

# Note: The poll also included Epstein questions which we already have in epstein_information_search.py

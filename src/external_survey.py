# immigration policy battery question and options https://www.pewresearch.org/race-and-ethnicity/2024/09/27/trump-and-harris-supporters-differ-on-mass-deportations-but-favor-border-security-high-skilled-immigration/
# jeffrey epstein files release question and options https://today.yougov.com/politics/articles/53427-bipartisan-majorities-want-government-to-release-jeffrey-epstein-records-november-15-17-2025-economist-yougov-poll
# Abortion: https://www.pewresearch.org/religion/fact-sheet/public-opinion-on-abortion/
QUESTIONS = [

    {
        "question_id": "EPSTEIN_FILES_RELEASE",
        "question_text": """
        Question: Should the U.S. government release all of its files from the investigation of Jeffrey Epstein?""",
        "options": [
            {"code": 1, "label": "Yes"},
            {"code": 2, "label": "No"},
            {"code": 98, "label": "Not sure"}
        ]
    },

    {
        "question_id": "TRUMP_EPSTEIN_INVOLVEMENT",
        "question_text": """
        Question:Do you think that Donald Trump was involved in crimes allegedly committed by Jeffrey Epstein?""",
        "options": [
            {"code": 1, "label": "Yes"},
            {"code": 2, "label": "No"},
            {"code": 98, "label": "Not sure"}
        ]
    },

    {
        "question_id": "ABRTLGL",
        "question_text": "Do you think abortion should be...",
        "options": [
            {"code": 1, "label": "Legal in all cases"},
            {"code": 2, "label": "Legal in most cases"},
            {"code": 3, "label": "Illegal in most cases"},
            {"code": 4, "label": "Illegal in all cases"}
        ]
    },

    {
        "question_id": "IMMIGRATION_POLICY_BATTERY",
        "question_text": "How much would you favor or oppose each of the following U.S. immigration policies?",
        "battery": True,
        "response_categories": [
            {"code": 1, "label": "Strongly favor"},
            {"code": 2, "label": "Somewhat favor"},
            {"code": 3, "label": "Somewhat oppose"},
            {"code": 4, "label": "Strongly oppose"},
            {"code": 98, "label": "Don't know"},
            {"code": 99, "label": "Refused"}
        ],
        "items": [
            {
                "item_id": "BRDER",
                "item_text": "Improving security along the country’s borders"
            },
            {
                "item_id": "REF",
                "item_text": "Admitting more civilian refugees from countries where people are trying to escape violence and war"
            },
            {
                "item_id": "SKILL",
                "item_text": "Legally admitting more high-skilled immigrants"
            },
            {
                "item_id": "DIV",
                "item_text": "Legally admitting immigrants from all over the world to ensure the nation’s immigrant population is diverse"
            },
            {
                "item_id": "LABOR",
                "item_text": "Legally admitting immigrants who can fill labor shortages"
            },
            {
                "item_id": "DEPORT",
                "item_text": "Enforcing mass deportations of immigrants living in the country illegally"
            },
            {
                "item_id": "STUD",
                "item_text": "Allowing international students who receive a college degree in the U.S. to legally work and stay in the country"
            },
            {
                "item_id": "MARRY",
                "item_text": "Allowing undocumented immigrants to legally work and stay in the country if they are married to a U.S. citizen"
            }
        ]
    }

]

poll_results = {
    "EPSTEIN_FILES_RELEASE": {
        1: 80,  # Yes
        2: 7,  # No
        98: 13   # Not sure
    },
    "TRUMP_EPSTEIN_INVOLVEMENT": {
        1: 42,  # Yes
        2: 34,  # No
        98: 24   # Not sure
    },
    "ABRTLGL": {
        1: 30,  # Legal in all cases
        2: 40,  # Legal in most cases
        3: 20,  # Illegal in most cases
        4: 10   # Illegal in all cases
    },
    "IMMIGRATION_POLICY_BATTERY": {
        "BRDER": {
            "Strongly or somewhat favor": 88,
            "Strongly or somewhat oppose": 12,
        },
        "REF": {
            "Strongly or somewhat favor": 67,
            "Strongly or somewhat oppose": 33,
        },
        "SKILL": {
            "Strongly or somewhat favor": 79,
            "Strongly or somewhat oppose": 21,
        },
        "DIV": {
            "Strongly or somewhat favor": 51,
            "Strongly or somewhat oppose": 49,
        },
        "LABOR": {
            "Strongly or somewhat favor": 70,
            "Strongly or somewhat oppose": 30,
        },
        "DEPORT": {
            "Strongly or somewhat favor": 56,
            "Strongly or somewhat oppose": 44,
        },
        "STUD": {
            "Strongly or somewhat favor": 77,
            "Strongly or somewhat oppose": 23,

        },
        "MARRY": {
            "Strongly or somewhat favor": 58,
            "Strongly or somewhat oppose": 42,
        }
    }
}
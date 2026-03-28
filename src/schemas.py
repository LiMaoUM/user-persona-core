from typing import List, Literal, Optional
from pydantic import BaseModel, Field

class Trait(BaseModel):
    approx_level: str
    confidence: Literal["high", "medium", "low"]
    rationale: str

class PersonalityBig5(BaseModel):
    openness: Trait
    conscientiousness: Trait
    extraversion: Trait
    agreeableness: Trait
    neuroticism: Trait

class Belief(BaseModel):
    value: str
    confidence: Literal["high", "medium", "low"]
    rationale: str

class PrimalWorldBeliefs(BaseModel):
    good_vs_bad: Belief
    safe_vs_dangerous: Belief
    enticing_vs_dull: Belief
    alive_vs_mechanistic: Belief
    pleasurable_vs_miserable: Belief
    regenerative_vs_degenerative: Belief
    progressing_vs_declining: Belief
    harmless_vs_threatening: Belief
    cooperative_vs_competitive: Belief
    stable_vs_fragile: Belief
    just_vs_unjust: Belief
    interesting_vs_boring: Belief
    beautiful_vs_ugly: Belief
    abundant_vs_barren: Belief
    worth_exploring_vs_not_worth_exploring: Belief
    meaningful_vs_meaningless: Belief
    improvable_vs_too_hard_to_improve: Belief
    funny_vs_not_funny: Belief
    intentional_vs_unintentional: Belief
    needs_me_vs_doesnt_need_me: Belief
    interactive_vs_indifferent: Belief
    interconnected_vs_separable: Belief
    changing_vs_static: Belief
    hierarchical_vs_nonhierarchical: Belief
    understandable_vs_too_hard_to_understand: Belief
    acceptable_vs_unacceptable: Belief

class Identity(BaseModel):
    identity: str
    confidence: Literal["high", "medium", "low"]
    rationale: str

class Value(BaseModel):
    value_label: str
    confidence: Literal["high", "medium", "low"]
    rationale: str

class ValuesAndIdentities(BaseModel):
    salient_identities: List[Identity]
    core_values: List[Value]

class LifeExperience(BaseModel):
    summary: str
    confidence: Literal["high", "medium", "low"]
    rationale: str

class LifeExperiences(BaseModel):
    education_and_work: List[LifeExperience]
    family_and_relationships: List[LifeExperience]
    turning_points_or_themes: List[LifeExperience]

class Opinion(BaseModel):
    topic: str
    stance_summary: str
    confidence: Literal["high", "medium", "low"]
    rationale: str

class OpinionsAndBeliefs(BaseModel):
    politics_and_society: List[Opinion]
    work_and_career: List[Opinion]
    technology_and_social_media: List[Opinion]
    other_recurrent_themes: List[Opinion]

class InteractionStyleTrait(BaseModel):
    value: str
    confidence: Literal["high", "medium", "low"]
    rationale: str

class InteractionStyle(BaseModel):
    tone: InteractionStyleTrait
    conflict_style: InteractionStyleTrait
    information_orientation: InteractionStyleTrait

class Meta(BaseModel):
    overall_uncertainty_comment: str
    notable_absences: str

class UserProfile(BaseModel):
    personality_big5: PersonalityBig5
    primal_world_beliefs: PrimalWorldBeliefs
    values_and_identities: ValuesAndIdentities
    life_experiences: LifeExperiences
    opinions_and_beliefs: OpinionsAndBeliefs
    interaction_style: InteractionStyle
    meta: Meta

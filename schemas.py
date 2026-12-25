from dataclasses import dataclass, field
from typing import Any, Optional


# ==========================================
# Goal
# ==========================================

@dataclass
class Goal:
    goal_id: str
    description: str
    target: str
    input_data: str
    task_type: str
    objective: str
    data_status: str


# ==========================================
# GQM
# ==========================================

@dataclass
class Question:
    question_id: str
    goal_id: str
    question: str
    purpose: str
    required: bool = True


@dataclass
class Metric:
    metric_id: str
    question_id: str
    name: str
    description: str
    answer: Optional[str] = None
    status: str = "needs_confirmation"


# ==========================================
# Specification
# ==========================================

@dataclass
class SpecificationItem:
    specification_id: str
    item: str
    purpose: str
    requirement: str

    value: Any = None
    unit: Optional[str] = None
    constraints: list[Any] = field(default_factory=list)

    decision_criteria: Optional[str] = None
    decision_method: Optional[str] = None

    status: str = "needs_confirmation"
    reason: Optional[str] = None

    source_question_ids: list[str] = field(default_factory=list)
    source_metric_ids: list[str] = field(default_factory=list)


@dataclass
class ClassificationCategory:
    label: str
    definition: str
    decision_criteria: Optional[str] = None
    examples: list[str] = field(default_factory=list)
    exclusions: list[str] = field(default_factory=list)
    status: str = "needs_confirmation"


@dataclass
class UnresolvedItem:
    unresolved_id: str
    specification_id: str
    missing_information: str
    why_needed: str
    confirmation_question: str
    decision_method: Optional[str] = None
    priority: str = "medium"


# ==========================================
# Taxonomy (Method C)
# ==========================================

@dataclass
class TaxonomyItem:
    taxonomy_id: str
    name: str
    layer: str
    description: str
    applicable_task_types: list[str] = field(default_factory=list)


# ==========================================
# Validation
# ==========================================

@dataclass
class Validation:
    validation_id: str
    specification_id: Optional[str]
    result: str
    reason: str
    related_metric_ids: list[str] = field(default_factory=list)


# ==========================================
# Specification Document
# ==========================================

@dataclass
class SpecificationDocument:
    document_status: str
    dataset_overview: dict
    data_structure: dict
    classification: dict
    annotation: dict
    data_collection: dict
    quality: dict
    dataset_composition: dict
    additional_requirements: list[dict]
    unresolved_items: list[dict]


# ==========================================
# Experiment Result
# ==========================================

@dataclass
class ExperimentResult:
    experiment_id: str
    method: str
    method_version: str
    goal: dict
    intermediate_data: dict
    specification_document: dict
    validation: dict

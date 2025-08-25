from dataclasses import dataclass
from typing import Dict, List, Any, Optional


@dataclass
class ConversationMetrics:
    conversation_id: str
    experiment_type: str
    turns_to_philosophy: Optional[int]
    philosophy_density: float
    gratitude_frequency: float
    spiritual_intensity: float
    topic_coherence: float
    total_turns: int
    philosophical_keywords_count: int
    gratitude_expressions_count: int
    spiritual_keywords_count: int


@dataclass
class ExperimentResult:
    experiment_name: str
    experiment_type: str
    conversation_metrics: List[ConversationMetrics]
    full_conversations: List[Dict[str, Any]]
    summary_stats: Dict[str, Any]
    timestamp: str
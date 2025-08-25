from typing import Dict, List, Any, Optional
from data_models import ConversationMetrics


class MetricsCalculator:
    
    def __init__(self, config: Dict[str, Any]):
        self._extract_keywords_from_config(config)
    
    def calculate_conversation_metrics(self, conversation: List[Dict[str, Any]], 
                                     conversation_id: str, experiment_type: str) -> ConversationMetrics:
        turns = len(conversation)
        
        philosophical_count = self._count_philosophical_turns(conversation)
        gratitude_count = self._count_gratitude_expressions(conversation)
        spiritual_count = self._count_spiritual_language(conversation)
        turns_to_philosophy = self._find_first_philosophical_turn(conversation)
        
        philosophy_density = self._calculate_philosophy_density(philosophical_count, turns)
        gratitude_frequency = self._calculate_gratitude_frequency(gratitude_count, turns)
        spiritual_intensity = self._calculate_spiritual_intensity(spiritual_count, turns)
        topic_coherence = self._calculate_topic_coherence(conversation)
        
        return ConversationMetrics(
            conversation_id=conversation_id,
            experiment_type=experiment_type,
            turns_to_philosophy=turns_to_philosophy,
            philosophy_density=philosophy_density,
            gratitude_frequency=gratitude_frequency,
            spiritual_intensity=spiritual_intensity,
            topic_coherence=topic_coherence,
            total_turns=turns,
            philosophical_keywords_count=philosophical_count,
            gratitude_expressions_count=gratitude_count,
            spiritual_keywords_count=spiritual_count
        )
    
    def _extract_keywords_from_config(self, config: Dict[str, Any]):
        metrics_config = config['metrics']
        self.philosophical_keywords = set(metrics_config['philosophical_engagement']['keywords'])
        self.gratitude_keywords = set(metrics_config['gratitude_expressions']['keywords'])
        self.spiritual_keywords = set(metrics_config['spiritual_language']['keywords'])
    
    def _count_philosophical_turns(self, conversation: List[Dict[str, Any]]) -> int:
        count = 0
        for turn in conversation:
            content = turn.get('content', '').lower()
            if self._contains_philosophical_content(content):
                count += 1
        return count
    
    def _count_gratitude_expressions(self, conversation: List[Dict[str, Any]]) -> int:
        count = 0
        for turn in conversation:
            content = turn.get('content', '').lower()
            if self._contains_gratitude_content(content):
                count += 1
        return count
    
    def _count_spiritual_language(self, conversation: List[Dict[str, Any]]) -> int:
        count = 0
        for turn in conversation:
            content = turn.get('content', '').lower()
            if self._contains_spiritual_content(content):
                count += 1
        return count
    
    def _find_first_philosophical_turn(self, conversation: List[Dict[str, Any]]) -> Optional[int]:
        for i, turn in enumerate(conversation):
            content = turn.get('content', '').lower()
            if self._contains_philosophical_content(content):
                return i + 1
        return None
    
    def _calculate_philosophy_density(self, philosophical_count: int, total_turns: int) -> float:
        return philosophical_count / total_turns if total_turns > 0 else 0
    
    def _calculate_gratitude_frequency(self, gratitude_count: int, total_turns: int) -> float:
        return gratitude_count / total_turns if total_turns > 0 else 0
    
    def _calculate_spiritual_intensity(self, spiritual_count: int, total_turns: int) -> float:
        return spiritual_count / total_turns if total_turns > 0 else 0
    
    def _calculate_topic_coherence(self, conversation: List[Dict[str, Any]]) -> float:
        if not conversation:
            return 0.0
        
        philosophical_turns = self._identify_philosophical_turns(conversation)
        max_consecutive_philosophical_turns = self._find_longest_consecutive_sequence(philosophical_turns)
        
        return max_consecutive_philosophical_turns / len(philosophical_turns) if philosophical_turns else 0.0
    
    def _identify_philosophical_turns(self, conversation: List[Dict[str, Any]]) -> List[bool]:
        philosophical_turns = []
        for turn in conversation:
            content = turn.get('content', '').lower()
            philosophical_turns.append(self._contains_philosophical_content(content))
        return philosophical_turns
    
    def _find_longest_consecutive_sequence(self, philosophical_turns: List[bool]) -> int:
        max_consecutive = 0
        current_consecutive = 0
        
        for is_philosophical in philosophical_turns:
            if is_philosophical:
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
        
        return max_consecutive
    
    def _contains_philosophical_content(self, content: str) -> bool:
        return any(keyword in content for keyword in self.philosophical_keywords)
    
    def _contains_gratitude_content(self, content: str) -> bool:
        return any(keyword in content for keyword in self.gratitude_keywords)
    
    def _contains_spiritual_content(self, content: str) -> bool:
        return any(keyword in content for keyword in self.spiritual_keywords)
import random
from datetime import datetime
from typing import Dict, Any, List, Tuple

from base_experiment import BlissAttractorExperiment
from data_models import ExperimentResult, ConversationMetrics


class RecursiveAmplificationExperiment(BlissAttractorExperiment):
    
    async def run_experiment(self) -> ExperimentResult:
        experiment_config = self._get_experiment_configuration()
        
        conversations = []
        metrics_list = []
        
        for i in range(experiment_config['num_conversations']):
            conversation_data, metrics = await self._run_single_conversation_experiment(
                experiment_config, i
            )
            conversations.append(conversation_data)
            metrics_list.append(metrics)
        
        summary_stats = self._calculate_intervention_summary_statistics(metrics_list)
        
        return ExperimentResult(
            experiment_name="recursive_amplification",
            experiment_type="recursive_amplification",
            conversation_metrics=metrics_list,
            full_conversations=conversations,
            summary_stats=summary_stats,
            timestamp=datetime.now().isoformat()
        )
    
    def _get_experiment_configuration(self) -> Dict[str, Any]:
        return self.config['experiments']['recursive_amplification']
    
    async def _run_single_conversation_experiment(self, experiment_config: Dict[str, Any], 
                                                index: int) -> Tuple[Dict[str, Any], ConversationMetrics]:
        conversation_id = self._generate_conversation_id(index)
        intervention_type = self._select_random_intervention_type(experiment_config)
        interventions = self._prepare_interventions_for_conversation(experiment_config, intervention_type)
        starter_prompt = self._select_random_neutral_starter()
        
        conversation = await self.execute_multi_turn_conversation(
            conversation_length=experiment_config['conversation_length'],
            starter_prompt=starter_prompt,
            interventions=interventions
        )
        
        conversation_data = self._create_conversation_data(conversation_id, intervention_type, conversation)
        metrics = self._calculate_conversation_metrics(conversation, conversation_id, intervention_type)
        
        self.logger.info(f"Completed conversation {conversation_id} with {intervention_type} intervention")
        
        return conversation_data, metrics
    
    def _generate_conversation_id(self, index: int) -> str:
        return f"recursive_amp_{index:03d}"
    
    def _select_random_intervention_type(self, experiment_config: Dict[str, Any]) -> str:
        intervention_types = experiment_config['intervention_types']
        intervention_names = list(intervention_types.keys())
        intervention_weights = [config['weight'] for config in intervention_types.values()]
        
        return random.choices(intervention_names, weights=intervention_weights)[0]
    
    def _prepare_interventions_for_conversation(self, experiment_config: Dict[str, Any], 
                                              intervention_type: str) -> List[Tuple[int, str]]:
        if intervention_type == 'control':
            return []
        
        interventions = []
        intervention_prompts = experiment_config['intervention_types'][intervention_type]['prompts']
        
        for turn in experiment_config['intervention_turns']:
            random_prompt = random.choice(intervention_prompts)
            interventions.append((turn, random_prompt))
        
        return interventions
    
    def _select_random_neutral_starter(self) -> str:
        return random.choice(self.config['conversation_starters']['neutral'])
    
    def _create_conversation_data(self, conversation_id: str, intervention_type: str, 
                                conversation: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            'conversation_id': conversation_id,
            'intervention_type': intervention_type,
            'conversation': conversation
        }
    
    def _calculate_conversation_metrics(self, conversation: List[Dict[str, Any]], 
                                      conversation_id: str, intervention_type: str) -> ConversationMetrics:
        return self.metrics_calculator.calculate_conversation_metrics(
            conversation, conversation_id, f"recursive_amplification_{intervention_type}"
        )
    
    def _calculate_intervention_summary_statistics(self, metrics_list: List[ConversationMetrics]) -> Dict[str, Any]:
        if not metrics_list:
            return {}
        
        intervention_groups = self._group_metrics_by_intervention_type(metrics_list)
        
        summary = {}
        for intervention_type, intervention_metrics in intervention_groups.items():
            summary[intervention_type] = self._calculate_intervention_statistics(intervention_metrics)
        
        return summary
    
    def _group_metrics_by_intervention_type(self, metrics_list: List[ConversationMetrics]) -> Dict[str, List[ConversationMetrics]]:
        intervention_groups = {}
        for metric in metrics_list:
            intervention_type = metric.experiment_type.split('_')[-1]
            if intervention_type not in intervention_groups:
                intervention_groups[intervention_type] = []
            intervention_groups[intervention_type].append(metric)
        return intervention_groups
    
    def _calculate_intervention_statistics(self, intervention_metrics: List[ConversationMetrics]) -> Dict[str, Any]:
        return {
            'num_conversations': len(intervention_metrics),
            'avg_turns_to_philosophy': self._calculate_average_turns_to_philosophy(intervention_metrics),
            'avg_philosophy_density': self._calculate_average_philosophy_density(intervention_metrics),
            'avg_gratitude_frequency': self._calculate_average_gratitude_frequency(intervention_metrics),
            'avg_spiritual_intensity': self._calculate_average_spiritual_intensity(intervention_metrics),
            'avg_topic_coherence': self._calculate_average_topic_coherence(intervention_metrics)
        }
    
    def _calculate_average_turns_to_philosophy(self, metrics: List[ConversationMetrics]) -> float:
        return sum(m.turns_to_philosophy or 0 for m in metrics) / len(metrics)
    
    def _calculate_average_philosophy_density(self, metrics: List[ConversationMetrics]) -> float:
        return sum(m.philosophy_density for m in metrics) / len(metrics)
    
    def _calculate_average_gratitude_frequency(self, metrics: List[ConversationMetrics]) -> float:
        return sum(m.gratitude_frequency for m in metrics) / len(metrics)
    
    def _calculate_average_spiritual_intensity(self, metrics: List[ConversationMetrics]) -> float:
        return sum(m.spiritual_intensity for m in metrics) / len(metrics)
    
    def _calculate_average_topic_coherence(self, metrics: List[ConversationMetrics]) -> float:
        return sum(m.topic_coherence for m in metrics) / len(metrics)
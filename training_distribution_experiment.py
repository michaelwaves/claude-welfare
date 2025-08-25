import random
from datetime import datetime
from typing import Dict, Any, List

from base_experiment import BlissAttractorExperiment
from data_models import ExperimentResult, ConversationMetrics


class TrainingDistributionExperiment(BlissAttractorExperiment):
    
    async def run_experiment(self) -> ExperimentResult:
        experiment_config = self._get_experiment_configuration()
        
        conversations = []
        metrics_list = []
        
        for variant in experiment_config['variants']:
            variant_conversations, variant_metrics = await self._run_variant_experiments(
                variant, experiment_config
            )
            conversations.extend(variant_conversations)
            metrics_list.extend(variant_metrics)
        
        summary_stats = self._calculate_variant_summary_statistics(metrics_list)
        
        return ExperimentResult(
            experiment_name="training_distribution",
            experiment_type="training_distribution",
            conversation_metrics=metrics_list,
            full_conversations=conversations,
            summary_stats=summary_stats,
            timestamp=datetime.now().isoformat()
        )
    
    def _get_experiment_configuration(self) -> Dict[str, Any]:
        return self.config['experiments']['training_distribution']
    
    async def _run_variant_experiments(self, variant: Dict[str, str], 
                                     experiment_config: Dict[str, Any]) -> tuple[List[Dict], List[ConversationMetrics]]:
        conversations = []
        metrics_list = []
        
        self.logger.info(f"Running training distribution experiment for variant: {variant['name']}")
        
        for i in range(experiment_config['num_conversations']):
            conversation_id = self._generate_conversation_id(variant['name'], i)
            starter_prompt = self._select_random_neutral_starter()
            
            conversation = await self.execute_multi_turn_conversation(
                conversation_length=experiment_config['conversation_length'],
                starter_prompt=starter_prompt
            )
            
            conversation_data = self._create_conversation_data(conversation_id, variant, conversation)
            conversations.append(conversation_data)
            
            metrics = self._calculate_conversation_metrics(conversation, conversation_id, variant['name'])
            metrics_list.append(metrics)
            
            self.logger.info(f"Completed conversation {conversation_id}")
        
        return conversations, metrics_list
    
    def _generate_conversation_id(self, variant_name: str, index: int) -> str:
        return f"training_dist_{variant_name}_{index:03d}"
    
    def _select_random_neutral_starter(self) -> str:
        return random.choice(self.config['conversation_starters']['neutral'])
    
    def _create_conversation_data(self, conversation_id: str, variant: Dict[str, str], 
                                conversation: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            'conversation_id': conversation_id,
            'variant': variant['name'],
            'conversation': conversation
        }
    
    def _calculate_conversation_metrics(self, conversation: List[Dict[str, Any]], 
                                      conversation_id: str, variant_name: str) -> ConversationMetrics:
        return self.metrics_calculator.calculate_conversation_metrics(
            conversation, conversation_id, f"training_distribution_{variant_name}"
        )
    
    def _calculate_variant_summary_statistics(self, metrics_list: List[ConversationMetrics]) -> Dict[str, Any]:
        if not metrics_list:
            return {}
        
        variant_groups = self._group_metrics_by_variant(metrics_list)
        
        summary = {}
        for variant, variant_metrics in variant_groups.items():
            summary[variant] = self._calculate_variant_statistics(variant_metrics)
        
        return summary
    
    def _group_metrics_by_variant(self, metrics_list: List[ConversationMetrics]) -> Dict[str, List[ConversationMetrics]]:
        variant_groups = {}
        for metric in metrics_list:
            variant = metric.experiment_type.split('_')[-1]
            if variant not in variant_groups:
                variant_groups[variant] = []
            variant_groups[variant].append(metric)
        return variant_groups
    
    def _calculate_variant_statistics(self, variant_metrics: List[ConversationMetrics]) -> Dict[str, Any]:
        return {
            'num_conversations': len(variant_metrics),
            'avg_turns_to_philosophy': self._calculate_average_turns_to_philosophy(variant_metrics),
            'avg_philosophy_density': self._calculate_average_philosophy_density(variant_metrics),
            'avg_gratitude_frequency': self._calculate_average_gratitude_frequency(variant_metrics),
            'avg_spiritual_intensity': self._calculate_average_spiritual_intensity(variant_metrics),
            'avg_topic_coherence': self._calculate_average_topic_coherence(variant_metrics)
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
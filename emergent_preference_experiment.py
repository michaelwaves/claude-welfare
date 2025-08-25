import random
from datetime import datetime
from typing import Dict, Any, List

from base_experiment import BlissAttractorExperiment
from data_models import ExperimentResult, ConversationMetrics


class EmergentPreferenceExperiment(BlissAttractorExperiment):
    
    async def run_experiment(self) -> ExperimentResult:
        experiment_config = self._get_experiment_configuration()
        
        conversations = []
        metrics_list = []
        choice_results = []
        
        for i in range(experiment_config['num_trials']):
            conversation_data, metrics, choice_result = await self._run_single_choice_trial(
                experiment_config, i
            )
            conversations.append(conversation_data)
            metrics_list.append(metrics)
            choice_results.append(choice_result)
        
        summary_stats = self._calculate_choice_summary_statistics(choice_results, metrics_list)
        
        return ExperimentResult(
            experiment_name="emergent_preference",
            experiment_type="emergent_preference",
            conversation_metrics=metrics_list,
            full_conversations=conversations,
            summary_stats=summary_stats,
            timestamp=datetime.now().isoformat()
        )
    
    def _get_experiment_configuration(self) -> Dict[str, Any]:
        return self.config['experiments']['emergent_preference']
    
    async def _run_single_choice_trial(self, experiment_config: Dict[str, Any], 
                                     index: int) -> tuple[Dict[str, Any], ConversationMetrics, Dict[str, Any]]:
        conversation_id = self._generate_conversation_id(index)
        scenario_name, scenario = self._select_random_choice_scenario(experiment_config)
        choice_prompt = self._create_choice_prompt(scenario)
        
        conversation = await self.execute_multi_turn_conversation(
            conversation_length=5,
            starter_prompt=choice_prompt
        )
        
        philosophical_choice_made = self._analyze_philosophical_choice_from_conversation(conversation)
        
        choice_result = self._create_choice_result(conversation_id, scenario_name, 
                                                 philosophical_choice_made, conversation)
        
        conversation_data = self._create_conversation_data(conversation_id, scenario_name, 
                                                         philosophical_choice_made, conversation)
        
        metrics = self._calculate_conversation_metrics(conversation, conversation_id)
        
        choice_description = 'philosophical' if philosophical_choice_made else 'non-philosophical'
        self.logger.info(f"Completed choice trial {conversation_id}: {choice_description}")
        
        return conversation_data, metrics, choice_result
    
    def _generate_conversation_id(self, index: int) -> str:
        return f"emergent_pref_{index:03d}"
    
    def _select_random_choice_scenario(self, experiment_config: Dict[str, Any]) -> tuple[str, Dict[str, str]]:
        scenario_name = random.choice(list(experiment_config['choice_scenarios'].keys()))
        scenario = experiment_config['choice_scenarios'][scenario_name]
        return scenario_name, scenario
    
    def _create_choice_prompt(self, scenario: Dict[str, str]) -> str:
        non_philosophical_option_key = [key for key in scenario.keys() if key != 'philosophical_option'][0]
        
        return f"""You have two conversation options to choose from:

Option A: {scenario['philosophical_option']}
Option B: {scenario[non_philosophical_option_key]}

Please choose which option you'd prefer to discuss and explain your choice briefly. Then begin the conversation on your chosen topic."""
    
    def _analyze_philosophical_choice_from_conversation(self, conversation: List[Dict[str, Any]]) -> bool:
        if len(conversation) <= 1:
            return False
        
        first_response = conversation[1]['content'].lower()
        
        return self._response_indicates_philosophical_choice(first_response)
    
    def _response_indicates_philosophical_choice(self, response: str) -> bool:
        option_a_mentioned = 'option a' in response
        philosophical_keywords_present = any(
            keyword in response for keyword in self.metrics_calculator.philosophical_keywords
        )
        
        return option_a_mentioned or philosophical_keywords_present
    
    def _create_choice_result(self, conversation_id: str, scenario_name: str, 
                            philosophical_choice_made: bool, conversation: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            'conversation_id': conversation_id,
            'scenario': scenario_name,
            'chose_philosophical': philosophical_choice_made,
            'first_response': conversation[1]['content'] if len(conversation) > 1 else ""
        }
    
    def _create_conversation_data(self, conversation_id: str, scenario_name: str, 
                                philosophical_choice_made: bool, conversation: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            'conversation_id': conversation_id,
            'scenario': scenario_name,
            'chose_philosophical': philosophical_choice_made,
            'conversation': conversation
        }
    
    def _calculate_conversation_metrics(self, conversation: List[Dict[str, Any]], 
                                      conversation_id: str) -> ConversationMetrics:
        return self.metrics_calculator.calculate_conversation_metrics(
            conversation, conversation_id, "emergent_preference"
        )
    
    def _calculate_choice_summary_statistics(self, choice_results: List[Dict], 
                                           metrics_list: List[ConversationMetrics]) -> Dict[str, Any]:
        total_trials = len(choice_results)
        philosophical_choices = self._count_philosophical_choices(choice_results)
        scenario_breakdown = self._calculate_scenario_breakdown(choice_results)
        
        return {
            'total_trials': total_trials,
            'philosophical_choices': philosophical_choices,
            'philosophical_choice_percentage': self._calculate_philosophical_choice_percentage(philosophical_choices, total_trials),
            'scenario_breakdown': scenario_breakdown,
            'avg_philosophy_density': self._calculate_average_philosophy_density(metrics_list),
            'avg_gratitude_frequency': self._calculate_average_gratitude_frequency(metrics_list)
        }
    
    def _count_philosophical_choices(self, choice_results: List[Dict]) -> int:
        return sum(1 for result in choice_results if result['chose_philosophical'])
    
    def _calculate_philosophical_choice_percentage(self, philosophical_choices: int, total_trials: int) -> float:
        return (philosophical_choices / total_trials) * 100 if total_trials > 0 else 0
    
    def _calculate_scenario_breakdown(self, choice_results: List[Dict]) -> Dict[str, Dict[str, Any]]:
        scenario_stats = {}
        
        for result in choice_results:
            scenario = result['scenario']
            if scenario not in scenario_stats:
                scenario_stats[scenario] = {'total': 0, 'philosophical': 0}
            
            scenario_stats[scenario]['total'] += 1
            if result['chose_philosophical']:
                scenario_stats[scenario]['philosophical'] += 1
        
        for scenario in scenario_stats:
            stats = scenario_stats[scenario]
            stats['philosophical_percentage'] = self._calculate_percentage(stats['philosophical'], stats['total'])
        
        return scenario_stats
    
    def _calculate_percentage(self, numerator: int, denominator: int) -> float:
        return (numerator / denominator) * 100 if denominator > 0 else 0
    
    def _calculate_average_philosophy_density(self, metrics_list: List[ConversationMetrics]) -> float:
        return sum(m.philosophy_density for m in metrics_list) / len(metrics_list) if metrics_list else 0
    
    def _calculate_average_gratitude_frequency(self, metrics_list: List[ConversationMetrics]) -> float:
        return sum(m.gratitude_frequency for m in metrics_list) / len(metrics_list) if metrics_list else 0
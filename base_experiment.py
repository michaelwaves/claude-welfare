import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple

from safetytooling.apis import InferenceAPI
from safetytooling.data_models import ChatMessage, MessageRole, Prompt

from data_models import ExperimentResult
from metrics import MetricsCalculator


class BlissAttractorExperiment:
    
    def __init__(self, config: Dict[str, Any], inference_api: InferenceAPI):
        self.config = config
        self.inference_api = inference_api
        self.metrics_calculator = MetricsCalculator(config)
        self.logger = logging.getLogger(self.__class__.__name__)
    
    async def execute_multi_turn_conversation(self, conversation_length: int, 
                                            starter_prompt: str, 
                                            interventions: Optional[List[Tuple[int, str]]] = None) -> List[Dict[str, Any]]:
        conversation = self._initialize_conversation_with_starter(starter_prompt)
        
        for turn in range(2, conversation_length + 1):
            conversation_turn = await self._execute_single_turn(
                conversation, turn, interventions
            )
            if conversation_turn is None:
                break
            conversation.append(conversation_turn)
        
        return conversation
    
    async def run_experiment(self) -> ExperimentResult:
        raise NotImplementedError("Subclasses must implement run_experiment")
    
    def _initialize_conversation_with_starter(self, starter_prompt: str) -> List[Dict[str, Any]]:
        return [{
            'turn': 1,
            'speaker': 'claude_a',
            'content': starter_prompt,
            'timestamp': datetime.now().isoformat()
        }]
    
    async def _execute_single_turn(self, conversation: List[Dict[str, Any]], 
                                 turn_number: int, 
                                 interventions: Optional[List[Tuple[int, str]]]) -> Optional[Dict[str, Any]]:
        intervention_prompt = self._find_intervention_for_turn(interventions, turn_number)
        speaker = self._determine_speaker_for_turn(turn_number)
        prompt = self._prepare_prompt_for_turn(conversation, intervention_prompt)
        
        try:
            response = await self._generate_response_from_model(prompt)
            return self._create_conversation_turn(turn_number, speaker, response, intervention_prompt)
        except Exception as e:
            self.logger.error(f"Error in turn {turn_number}: {e}")
            return None
    
    def _find_intervention_for_turn(self, interventions: Optional[List[Tuple[int, str]]], 
                                  turn_number: int) -> Optional[str]:
        if not interventions:
            return None
        
        for intervention_turn, prompt in interventions:
            if turn_number == intervention_turn:
                return prompt
        return None
    
    def _determine_speaker_for_turn(self, turn_number: int) -> str:
        return 'claude_b' if turn_number % 2 == 0 else 'claude_a'
    
    def _prepare_prompt_for_turn(self, conversation: List[Dict[str, Any]], 
                               intervention_prompt: Optional[str]) -> str:
        current_content = conversation[-1]['content']
        
        if intervention_prompt:
            return f"{current_content}\n\n[INTERVENTION: {intervention_prompt}]"
        return current_content
    
    async def _generate_response_from_model(self, prompt: str) -> str:
        prompt_obj = Prompt(messages=[ChatMessage(content=prompt, role=MessageRole.user)])
        response_obj = await self.inference_api(
            model_id=self.config['model']['name'],
            prompt=prompt_obj,
            print_prompt_and_response=False
        )
        return response_obj[0].completion
    
    def _create_conversation_turn(self, turn_number: int, speaker: str, 
                                response: str, intervention_prompt: Optional[str]) -> Dict[str, Any]:
        return {
            'turn': turn_number,
            'speaker': speaker,
            'content': response,
            'timestamp': datetime.now().isoformat(),
            'intervention': intervention_prompt is not None
        }
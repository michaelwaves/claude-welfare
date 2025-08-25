import json
import logging
import yaml
from dataclasses import asdict
from pathlib import Path
from typing import Dict, Any, List

from safetytooling.apis import InferenceAPI
from safetytooling.utils import utils

from data_models import ExperimentResult
from training_distribution_experiment import TrainingDistributionExperiment
from recursive_amplification_experiment import RecursiveAmplificationExperiment
from emergent_preference_experiment import EmergentPreferenceExperiment


class ExperimentRunner:
    
    def __init__(self, config_path: str):
        self.config = self._load_configuration(config_path)
        self._setup_logging()
        self.output_dir = self._create_output_directory()
        self.inference_api = self._initialize_inference_api()
        self.logger = logging.getLogger(self.__class__.__name__)
    
    async def execute_all_enabled_experiments(self) -> List[ExperimentResult]:
        results = []
        experiments_config = self.config['experiments']
        
        if self._is_training_distribution_enabled(experiments_config):
            result = await self._execute_training_distribution_experiment()
            results.append(result)
            self._save_experiment_result(result)
        
        if self._is_recursive_amplification_enabled(experiments_config):
            result = await self._execute_recursive_amplification_experiment()
            results.append(result)
            self._save_experiment_result(result)
        
        if self._is_emergent_preference_enabled(experiments_config):
            result = await self._execute_emergent_preference_experiment()
            results.append(result)
            self._save_experiment_result(result)
        
        return results
    
    def _load_configuration(self, config_path: str) -> Dict[str, Any]:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def _setup_logging(self):
        logging.basicConfig(
            level=getattr(logging, self.config['logging']['level']),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def _create_output_directory(self) -> Path:
        output_dir = Path(self.config['experiment']['output_dir'])
        output_dir.mkdir(exist_ok=True)
        return output_dir
    
    def _initialize_inference_api(self) -> InferenceAPI:
        utils.setup_environment()
        cache_dir = self.output_dir / ".cache"
        cache_dir.mkdir(exist_ok=True)
        return InferenceAPI(cache_dir=cache_dir)
    
    def _is_training_distribution_enabled(self, experiments_config: Dict[str, Any]) -> bool:
        return experiments_config['training_distribution']['enabled']
    
    def _is_recursive_amplification_enabled(self, experiments_config: Dict[str, Any]) -> bool:
        return experiments_config['recursive_amplification']['enabled']
    
    def _is_emergent_preference_enabled(self, experiments_config: Dict[str, Any]) -> bool:
        return experiments_config['emergent_preference']['enabled']
    
    async def _execute_training_distribution_experiment(self) -> ExperimentResult:
        self.logger.info("Starting Training Distribution Experiment")
        experiment = TrainingDistributionExperiment(self.config, self.inference_api)
        return await experiment.run_experiment()
    
    async def _execute_recursive_amplification_experiment(self) -> ExperimentResult:
        self.logger.info("Starting Recursive Amplification Experiment")
        experiment = RecursiveAmplificationExperiment(self.config, self.inference_api)
        return await experiment.run_experiment()
    
    async def _execute_emergent_preference_experiment(self) -> ExperimentResult:
        self.logger.info("Starting Emergent Preference Experiment")
        experiment = EmergentPreferenceExperiment(self.config, self.inference_api)
        return await experiment.run_experiment()
    
    def _save_experiment_result(self, result: ExperimentResult):
        timestamp = self._format_timestamp_for_filename(result.timestamp)
        base_filename = f"{result.experiment_name}_{timestamp}"
        
        self._save_result_as_json(result, base_filename)
        self._save_summary_statistics(result, base_filename)
        self._save_conversation_transcripts_if_enabled(result, base_filename)
        
        self.logger.info(f"Saved results to {self.output_dir / base_filename}")
    
    def _format_timestamp_for_filename(self, timestamp: str) -> str:
        return timestamp.replace(':', '-').split('.')[0]
    
    def _save_result_as_json(self, result: ExperimentResult, base_filename: str):
        json_path = self.output_dir / f"{base_filename}.json"
        with open(json_path, 'w') as f:
            json.dump(asdict(result), f, indent=2, default=str)
    
    def _save_summary_statistics(self, result: ExperimentResult, base_filename: str):
        summary_path = self.output_dir / f"{base_filename}_summary.json"
        with open(summary_path, 'w') as f:
            json.dump(result.summary_stats, f, indent=2, default=str)
    
    def _save_conversation_transcripts_if_enabled(self, result: ExperimentResult, base_filename: str):
        if self.config['output']['include_conversation_transcripts']:
            transcripts_path = self.output_dir / f"{base_filename}_conversations.json"
            with open(transcripts_path, 'w') as f:
                json.dump(result.full_conversations, f, indent=2, default=str)
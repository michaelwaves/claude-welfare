#!/usr/bin/env python3

import argparse
import asyncio
import os
import sys
from typing import List

from data_models import ExperimentResult
from experiment_runner import ExperimentRunner


def parse_command_line_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Run Bliss Attractor Research Experiments')
    parser.add_argument('--config', default='config.yaml', help='Path to configuration file')
    parser.add_argument('--experiment', 
                       choices=['training_distribution', 'recursive_amplification', 'emergent_preference'], 
                       help='Run only specific experiment')
    return parser.parse_args()


def validate_configuration_file_exists(config_path: str) -> bool:
    return os.path.exists(config_path)


def configure_single_experiment_execution(runner: ExperimentRunner, experiment_name: str):
    for exp_name in runner.config['experiments']:
        runner.config['experiments'][exp_name]['enabled'] = (exp_name == experiment_name)


def print_experiment_completion_summary(results: List[ExperimentResult], output_directory: str):
    print(f"\nCompleted {len(results)} experiments successfully!")
    print(f"Results saved to: {output_directory}")
    
    for result in results:
        print(f"\n{result.experiment_name.upper()} EXPERIMENT:")
        print(f"  Conversations: {len(result.conversation_metrics)}")
        if result.summary_stats:
            print(f"  Summary: {result.summary_stats}")


async def execute_experiments_with_configuration(config_path: str, specific_experiment: str | None = None) -> int:
    if not validate_configuration_file_exists(config_path):
        print(f"Configuration file {config_path} not found")
        return 1
    
    runner = ExperimentRunner(config_path)
    
    if specific_experiment:
        configure_single_experiment_execution(runner, specific_experiment)
    
    try:
        results = await runner.execute_all_enabled_experiments()
        print_experiment_completion_summary(results, str(runner.output_dir))
        return 0
        
    except Exception as e:
        print(f"Error running experiments: {e}")
        return 1


async def main() -> int:
    args = parse_command_line_arguments()
    return await execute_experiments_with_configuration(args.config, args.experiment)


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
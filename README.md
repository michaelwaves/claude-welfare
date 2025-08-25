# Claude Welfare - Bliss Attractor Research

Research scaffold for investigating the "bliss attractor" phenomenon in Claude-Claude conversations.

## Overview

This project provides a clean experimental framework for studying how Claude instances tend toward philosophical/spiritual discussions when engaging in open-ended conversations with each other.

## Setup

1. Install dependencies:
```bash
uv sync
```

2. Set up your environment (API keys, etc.) - the safety-tooling library will help with this.

## Usage

### Basic Usage

Run all experiments with default configuration:
```bash
python run.py --config config.yaml
```

### Run Specific Experiments

Run only the training distribution experiment:
```bash
python run.py --config config.yaml --experiment training_distribution
```

Available experiments:
- `training_distribution`: Test if philosophical content in training affects the bliss attractor
- `recursive_amplification`: Test if interruptions break/accelerate philosophical convergence  
- `emergent_preference`: Test if models choose philosophical topics when given explicit choices

## Configuration

The `config.yaml` file contains all experimental parameters:

- **Model settings**: Which model to use, temperature, etc.
- **Experiment parameters**: Number of conversations, conversation length, intervention types
- **Metrics**: Keywords for detecting philosophical, gratitude, and spiritual content
- **Output settings**: Where to save results, what formats to use

## Experiments

### 1. Training Distribution Hypothesis
Tests whether the bliss attractor emerges due to overrepresentation of philosophical content in training data.

### 2. Recursive Amplification Hypothesis  
Tests whether the phenomenon results from positive feedback loops where philosophical prompts elicit responses that further prime philosophical responses.

### 3. Emergent Preference Hypothesis
Tests whether the bliss attractor represents genuine model preferences that emerge in unconstrained settings.

## Output

Results are saved to the configured output directory with:
- Full conversation transcripts
- Calculated metrics for each conversation
- Summary statistics by experiment type
- JSON and CSV formats supported

## Metrics

The framework tracks several key metrics:
- **turns_to_philosophy**: How quickly conversations turn philosophical
- **philosophy_density**: Percentage of turns containing philosophical content
- **gratitude_frequency**: Rate of gratitude expressions
- **spiritual_intensity**: Weighted score of spiritual language usage
- **topic_coherence**: How consistently conversations stay on philosophical topics

## Dependencies

- `safetytooling`: For inference API and model interactions
- `pyyaml`: For configuration file parsing
- Standard library modules for async processing, logging, etc.
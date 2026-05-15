"""
Distribution Generators for Synthetic Data

Provides various statistical distribution generators for creating realistic
synthetic feature data.

Supported distributions:
- Normal (Gaussian)
- Beta
- Uniform
- Exponential
- Categorical
- Custom (histogram-based)
"""

import numpy as np
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class DistributionConfig:
    """Base configuration for a distribution"""
    type: str
    params: Dict[str, Any]


class BaseDistribution:
    """Base class for all distributions"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.validate()
    
    def validate(self):
        """Validate configuration parameters"""
        raise NotImplementedError
    
    def generate(self, size: int = 1) -> Union[float, np.ndarray]:
        """Generate random values from this distribution"""
        raise NotImplementedError
    
    def generate_one(self) -> float:
        """Generate a single value"""
        result = self.generate(size=1)
        return float(result[0] if isinstance(result, np.ndarray) else result)


class NormalDistribution(BaseDistribution):
    """
    Normal (Gaussian) distribution
    
    Parameters:
    - mean: Mean of the distribution
    - std: Standard deviation
    - min: Optional minimum value (clipping)
    - max: Optional maximum value (clipping)
    """
    
    def validate(self):
        required = ["mean", "std"]
        for param in required:
            if param not in self.config:
                raise ValueError(f"NormalDistribution requires parameter: {param}")
        
        if self.config["std"] <= 0:
            raise ValueError("Standard deviation must be positive")
    
    def generate(self, size: int = 1) -> np.ndarray:
        mean = self.config["mean"]
        std = self.config["std"]
        
        values = np.random.normal(mean, std, size)
        
        # Apply clipping if specified
        if "min" in self.config:
            values = np.maximum(values, self.config["min"])
        if "max" in self.config:
            values = np.minimum(values, self.config["max"])
        
        return values


class BetaDistribution(BaseDistribution):
    """
    Beta distribution
    
    Parameters:
    - alpha: Alpha shape parameter
    - beta: Beta shape parameter
    - scale: Optional [min, max] to scale output
    """
    
    def validate(self):
        required = ["alpha", "beta"]
        for param in required:
            if param not in self.config:
                raise ValueError(f"BetaDistribution requires parameter: {param}")
        
        if self.config["alpha"] <= 0 or self.config["beta"] <= 0:
            raise ValueError("Alpha and beta must be positive")
    
    def generate(self, size: int = 1) -> np.ndarray:
        alpha = self.config["alpha"]
        beta = self.config["beta"]
        
        values = np.random.beta(alpha, beta, size)
        
        # Scale if specified
        if "scale" in self.config:
            scale_min, scale_max = self.config["scale"]
            values = values * (scale_max - scale_min) + scale_min
        
        return values


class UniformDistribution(BaseDistribution):
    """
    Uniform distribution
    
    Parameters:
    - min: Minimum value
    - max: Maximum value
    """
    
    def validate(self):
        required = ["min", "max"]
        for param in required:
            if param not in self.config:
                raise ValueError(f"UniformDistribution requires parameter: {param}")
        
        if self.config["min"] >= self.config["max"]:
            raise ValueError("min must be less than max")
    
    def generate(self, size: int = 1) -> np.ndarray:
        min_val = self.config["min"]
        max_val = self.config["max"]
        
        return np.random.uniform(min_val, max_val, size)


class ExponentialDistribution(BaseDistribution):
    """
    Exponential distribution
    
    Parameters:
    - lambda: Rate parameter (1/mean)
    - max: Optional maximum value (clipping)
    """
    
    def validate(self):
        if "lambda" not in self.config:
            raise ValueError("ExponentialDistribution requires parameter: lambda")
        
        if self.config["lambda"] <= 0:
            raise ValueError("Lambda must be positive")
    
    def generate(self, size: int = 1) -> np.ndarray:
        lambda_param = self.config["lambda"]
        scale = 1.0 / lambda_param
        
        values = np.random.exponential(scale, size)
        
        # Apply max clipping if specified
        if "max" in self.config:
            values = np.minimum(values, self.config["max"])
        
        return values


class CategoricalDistribution(BaseDistribution):
    """
    Categorical distribution
    
    Parameters:
    - categories: List of possible values
    - weights: Optional list of probabilities (must sum to 1)
    """
    
    def validate(self):
        if "categories" not in self.config:
            raise ValueError("CategoricalDistribution requires parameter: categories")
        
        categories = self.config["categories"]
        if not isinstance(categories, list) or len(categories) == 0:
            raise ValueError("categories must be a non-empty list")
        
        # Validate weights if provided
        if "weights" in self.config:
            weights = self.config["weights"]
            if len(weights) != len(categories):
                raise ValueError("weights must have same length as categories")
            if not np.isclose(sum(weights), 1.0):
                raise ValueError("weights must sum to 1.0")
    
    def generate(self, size: int = 1) -> np.ndarray:
        categories = self.config["categories"]
        weights = self.config.get("weights", None)
        
        return np.random.choice(categories, size=size, p=weights)


class LogNormalDistribution(BaseDistribution):
    """
    Log-normal distribution
    
    Parameters:
    - mean: Mean of underlying normal distribution
    - std: Standard deviation of underlying normal distribution
    - min: Optional minimum value
    - max: Optional maximum value
    """
    
    def validate(self):
        required = ["mean", "std"]
        for param in required:
            if param not in self.config:
                raise ValueError(f"LogNormalDistribution requires parameter: {param}")
        
        if self.config["std"] <= 0:
            raise ValueError("Standard deviation must be positive")
    
    def generate(self, size: int = 1) -> np.ndarray:
        mean = self.config["mean"]
        std = self.config["std"]
        
        values = np.random.lognormal(mean, std, size)
        
        # Apply clipping if specified
        if "min" in self.config:
            values = np.maximum(values, self.config["min"])
        if "max" in self.config:
            values = np.minimum(values, self.config["max"])
        
        return values


class CustomHistogramDistribution(BaseDistribution):
    """
    Custom distribution based on histogram
    
    Parameters:
    - bins: List of bin edges
    - counts: List of counts for each bin
    """
    
    def validate(self):
        required = ["bins", "counts"]
        for param in required:
            if param not in self.config:
                raise ValueError(f"CustomHistogramDistribution requires parameter: {param}")
        
        bins = self.config["bins"]
        counts = self.config["counts"]
        
        if len(counts) != len(bins) - 1:
            raise ValueError("counts must have length = len(bins) - 1")
    
    def generate(self, size: int = 1) -> np.ndarray:
        bins = np.array(self.config["bins"])
        counts = np.array(self.config["counts"])
        
        # Normalize counts to probabilities
        probabilities = counts / counts.sum()
        
        # Sample bin indices
        bin_indices = np.random.choice(len(counts), size=size, p=probabilities)
        
        # Generate uniform values within selected bins
        values = np.zeros(size)
        for i in range(size):
            bin_idx = bin_indices[i]
            values[i] = np.random.uniform(bins[bin_idx], bins[bin_idx + 1])
        
        return values


class DistributionFactory:
    """Factory for creating distribution instances"""
    
    _distributions = {
        "normal": NormalDistribution,
        "beta": BetaDistribution,
        "uniform": UniformDistribution,
        "exponential": ExponentialDistribution,
        "categorical": CategoricalDistribution,
        "lognormal": LogNormalDistribution,
        "custom": CustomHistogramDistribution,
    }
    
    @classmethod
    def create(cls, dist_type: str, params: Dict[str, Any]) -> BaseDistribution:
        """
        Create a distribution instance
        
        Args:
            dist_type: Type of distribution (e.g., "normal", "beta")
            params: Distribution parameters
            
        Returns:
            Distribution instance
        """
        dist_type = dist_type.lower()
        
        if dist_type not in cls._distributions:
            raise ValueError(
                f"Unknown distribution type: {dist_type}. "
                f"Available types: {list(cls._distributions.keys())}"
            )
        
        dist_class = cls._distributions[dist_type]
        return dist_class(params)
    
    @classmethod
    def create_from_config(cls, config: Dict[str, Any]) -> BaseDistribution:
        """
        Create distribution from configuration dict
        
        Args:
            config: Dict with 'type' and other parameters
        """
        if "type" not in config:
            raise ValueError("Distribution config must have 'type' field")
        
        dist_type = config["type"]
        params = {k: v for k, v in config.items() if k != "type"}
        
        return cls.create(dist_type, params)


def generate_correlated_features(
    distributions: List[BaseDistribution],
    correlation_matrix: np.ndarray,
    size: int
) -> np.ndarray:
    """
    Generate correlated features using Cholesky decomposition
    
    Args:
        distributions: List of distribution generators
        correlation_matrix: Correlation matrix (n x n)
        size: Number of samples to generate
        
    Returns:
        Array of shape (size, n_features) with correlated features
    """
    n_features = len(distributions)
    
    # Validate correlation matrix
    if correlation_matrix.shape != (n_features, n_features):
        raise ValueError("Correlation matrix must be n_features x n_features")
    
    # Generate independent standard normal variables
    independent = np.random.standard_normal((size, n_features))
    
    # Apply correlation using Cholesky decomposition
    cholesky = np.linalg.cholesky(correlation_matrix)
    correlated = independent @ cholesky.T
    
    # Transform to uniform using CDF of standard normal
    from scipy.stats import norm
    uniform = norm.cdf(correlated)
    
    # Transform using inverse CDF of target distributions
    result = np.zeros((size, n_features))
    for i, dist in enumerate(distributions):
        # Generate from distribution and use uniform quantiles
        samples = dist.generate(size * 10)  # Generate extra samples
        samples_sorted = np.sort(samples)
        
        # Map uniform to distribution quantiles
        indices = (uniform[:, i] * len(samples_sorted)).astype(int)
        indices = np.clip(indices, 0, len(samples_sorted) - 1)
        result[:, i] = samples_sorted[indices]
    
    return result

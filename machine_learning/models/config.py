"""Closed configuration for externally ordered, constant-step SGD."""
from dataclasses import dataclass
import math


def require(condition):
    if not condition:
        raise ValueError("Invalid logistic configuration, input or state")


@dataclass(frozen=True, slots=True)
class Config:
    seed: int = 42
    epochs: int = 10
    eta0: float = 0.001
    alpha: float = 0.0001
    threshold: float = 0.5

    def __post_init__(self):
        self._validate_common()
        require(type(self.epochs) is int and 1 <= self.epochs <= 10)

    def _validate_common(self):
        require(type(self.seed) is int and self.seed in (42, 123, 2026))
        require(type(self.eta0) is float and self.eta0 in (0.001, 0.01))
        require(type(self.alpha) is float and self.alpha in (0.0001, 0.001))
        require(type(self.threshold) is float and math.isfinite(self.threshold)
                and 0 < self.threshold < 1)

    def settings(self):
        return dict(loss="log_loss", penalty="l2", learning_rate="constant",
                    eta0=self.eta0, alpha=self.alpha, fit_intercept=True,
                    average=False, warm_start=False, early_stopping=False,
                    shuffle=False, class_weight=None, n_jobs=1, random_state=self.seed,
                    max_iter=1, tol=None)


@dataclass(frozen=True, slots=True)
class HeartConfig(Config):
    def __post_init__(self):
        self._validate_common()
        require(type(self.epochs) is int and self.epochs in (10, 50))
        require(self.threshold == 0.5)


@dataclass(frozen=True, slots=True)
class ReadmissionConfig(Config):
    def __post_init__(self):
        self._validate_common()
        require(type(self.epochs) is int and self.epochs == 10)
        require(self.threshold == 0.5)

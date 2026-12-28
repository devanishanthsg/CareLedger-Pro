"""One explicit public fit per epoch. Inputs are dense M03 feature arrays."""
import numpy as np
from scipy.special import expit
from sklearn.linear_model import SGDClassifier
from threadpoolctl import threadpool_limits

from .config import require
from .state import State


def _matrix(spec, state, x):
    require(type(state) is State)
    state.check(spec)
    require(type(x) is np.ndarray and x.dtype == np.float32 and x.ndim == 2)
    require(x.shape[0] > 0 and x.shape[1] == spec.dimension and np.isfinite(x).all())
    return x.astype(np.float64, order="C")


def epoch_order(config, epoch, size):
    require(type(epoch) is int and 0 <= epoch < config.epochs)
    sequence = np.random.SeedSequence([config.seed, 0, 0, epoch])
    return np.random.Generator(np.random.PCG64(sequence)).permutation(size)


def train(spec, initial, x, y):
    matrix = _matrix(spec, initial, x)
    require(type(y) is np.ndarray and y.shape == (len(matrix),) and y.dtype.kind in "iu")
    require(np.array_equal(np.unique(y), [0, 1]))
    config = initial.config
    state = initial
    with threadpool_limits(limits=1):
        for epoch in range(config.epochs):
            order = epoch_order(config, epoch, len(matrix))
            w, b = state.extract()
            estimator = SGDClassifier(**config.settings())
            estimator.fit(matrix[order], y[order], coef_init=w, intercept_init=b)
            require(np.array_equal(estimator.classes_, [0, 1]))
            require(estimator.n_iter_ == 1 and estimator.t_ == len(matrix) + 1)
            state = State(spec, config, estimator.coef_, estimator.intercept_)
    return state


def probabilities(spec, state, x):
    matrix = _matrix(spec, state, x)
    w, b = state.extract()
    with np.errstate(over="ignore", invalid="ignore"):
        scores = (matrix @ w.T + b).ravel()
    require(np.isfinite(scores).all())
    positive = expit(scores)
    require(np.isfinite(positive).all() and ((positive >= 0) & (positive <= 1)).all())
    return np.column_stack((1.0 - positive, positive))


def classify(spec, state, x):
    return (probabilities(spec, state, x)[:, 1] >= state.config.threshold).astype(np.int64)

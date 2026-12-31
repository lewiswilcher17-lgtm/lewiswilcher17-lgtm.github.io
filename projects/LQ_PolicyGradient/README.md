# Policy gradient for the noisy linear quadratic regulator

A reproduction of the four-dimensional example in Section 5.3 of Hambly, Xu and Yang, [Policy Gradient Methods for the Noisy Linear Quadratic Regulator over a Finite Horizon](https://arxiv.org/abs/2011.10300).

The system is `x[t+1] = A x[t] + B u[t] + noise` with actions `u[t] = -K[t] x[t]`. The aim is to find the gains `K` that minimise a quadratic cost over 10 time steps. There are 4 states and 2 actions, so 80 gains to learn.

## Notebooks

| File | What it does |
|---|---|
| `KnownParams.ipynb` | Gradient descent using the exact gradient, with `A` and `B` known. Checked against the optimal gains from the Riccati recursion. |
| `UnknownParams_.ipynb` | Gradient descent using a gradient estimated from simulated episode costs only, without using `A` or `B` in the updates. |

## Method when A and B are unknown

For each time step, the gain is perturbed by a random matrix `U` of length `r` in `m` simulated episodes. The gradient is estimated by

$$\widehat{\nabla}_t = \frac{D}{r^2}\frac{1}{m}\sum_{i=1}^{m} c_i U_i$$

where `c_i` is the total cost of episode `i` and `D = 8` is the number of entries in one gain matrix. One update of all the gains uses `10 * m` episodes.

## Result

![Error against gradient step](UnknownParams_50Seeds.png)

Settings: `m = 200`, `r = 1`, learning rate `1e-4`, 50 seeds. The error is the extra cost relative to the optimal cost.

| Step | Estimated gradient (mean) | Exact gradient |
|---|---|---|
| 100 | 0.0158 | 0.0141 |
| 1000 | 0.0118 | 0.0075 |

The estimate follows the exact gradient closely at first. Sampling noise then keeps it above.

Using fewer episodes makes the gap larger. With `m = 100` (5 seeds) the mean error at step 1000 is 0.0172:

![Error with m = 100](UnknownParams_1000Steps.png)

Doubling `m` roughly halves the gap to the exact gradient, but it also doubles the number of episodes per update.

## Running it

Needs Python 3 with `numpy`, `matplotlib` and Jupyter.

```
pip install numpy matplotlib jupyter
```

The 50 seed run takes a few minutes. Lower `n_seeds` for a quick test.

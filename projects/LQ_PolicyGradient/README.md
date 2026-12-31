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
 
## Results
 
All runs use `m = 200`, `r = 1` and 5 seeds. The error is the extra cost relative to the optimal cost.
 
### Estimated against exact gradient
 
![Error against gradient step](UnknownParams_1000Steps.png)
 
| Step | Estimated gradient (mean) | Exact gradient |
|---|---|---|
| 100 | 0.0159 | 0.0141 |
| 1000 | 0.0121 | 0.0075 |
 
The estimate follows the exact gradient closely at first. Sampling noise then keeps it above. The noise variance is proportional to `1/m`, so more episodes per update would close the gap, at a proportionally higher computational cost.
 
### Learning rates
 
![Error for five learning rates](UnknownParams_lr_100Steps.png)
 
| Learning rate | Mean error at step 1000 |
|---|---|
| 1e-5 | 0.0141 |
| 1e-4 | 0.0121 |
| 5e-4 | 0.0577 |
| 1e-3 | 0.1528 |
| 2e-3 | diverged in 5 of 5 seeds |
 
A small learning rate is slow. A large one falls quickly at first, but amplifies the noise and can diverge.
 
## Running it
 
Needs Python 3 with `numpy`, `matplotlib` and Jupyter.
 
```
pip install numpy matplotlib jupyter
```

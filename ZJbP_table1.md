| Dimension | StreamDiffusion | StreamFlow (Ours) |
|---|---|---|
| **Target Model** | Diffusion models (DDPM/DDIM) | Rectified Flow / Flow Matching |
| **Prediction Target** | Noise $\epsilon_\theta(x_t, t)$ | Velocity field $v_\theta(x_t, t)$ |
| **Scheduler Interface** | Assumes all samples in a batch share the same timestep $t$ | Supports heterogeneous timestep vector $\mathbf{t} = [t_0, \ldots, t_{N-1}]$, $t_i \neq t_j$ |
| **Batching Assumption** | Homogeneous batch: $X_t \in \mathbb{R}^{B \times C \times H \times W}$, uniform step size $\Delta t$ | Heterogeneous batch: each sample has independent step size $\Delta t_i$, requiring per-sample computation of window parameters $\lambda_{t_i}, \eta_{t_i}$ |
| **Timestep Semantics** | Noise level index; numerical changes do not affect computation graph structure | Time window index; cross-window transitions trigger computation graph structural branching |
| **TensorRT Compatibility** | Static graph compilation applies directly; timestep only changes embedding values | Requires runtime adaptive strategy: direct compilation for homogeneous batches, per-sample decomposition for heterogeneous batches |
| **Scheduler Reusability** | Does not support heterogeneous timesteps; passing them causes interface crash | Requires complete redesign of a vectorized scheduler (Algorithm 1, Equation 6) |
| **Pipeline Warmup Mechanism** | All queues initialized from the same noise distribution, window-agnostic | Requires window-aware independent buffer initialization to avoid cross-window state contamination |

**New Table 1.** Systematic comparison between StreamDiffusion and StreamFlow across scheduling interface, batching assumptions, timestep semantics, compilation strategy, and pipeline initialization. The several fundamental incompatibilities listed demonstrate why direct reparametrization of StreamDiffusion to the Rectified Flow setting is insufficient, motivating the full pipeline redesign presented in this work.

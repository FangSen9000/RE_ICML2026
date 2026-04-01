![](src/instaflow_0_9b.without_compat.png)

**New Figure 1.** Runtime log of `instaflow_0_9b` without the compatibility layer. The TensorRT engine is compiled successfully, but generation fails during CFG-enabled pipeline batching because the runtime batch exceeds the compiled profile.
